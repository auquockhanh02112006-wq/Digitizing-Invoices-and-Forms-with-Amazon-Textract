"""Unit tests for lambda/process_document/app.py."""

import importlib.util
import pathlib
from decimal import Decimal
from unittest.mock import MagicMock

import pytest

APP_PATH = pathlib.Path(__file__).resolve().parents[1] / "lambda" / "process_document" / "app.py"


def load_process_module():
    spec = importlib.util.spec_from_file_location("process_document_app", APP_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def assert_no_floats(obj):
    if isinstance(obj, float):
        raise AssertionError(f"Found raw Python float in DynamoDB item: {obj}")
    if isinstance(obj, dict):
        for v in obj.values():
            assert_no_floats(v)
    elif isinstance(obj, list):
        for v in obj:
            assert_no_floats(v)


def test_compute_doc_id_is_idempotent():
    mod = load_process_module()
    id1 = mod.compute_doc_id("my-bucket", "incoming/invoice/INV_001.jpg")
    id2 = mod.compute_doc_id("my-bucket", "incoming/invoice/INV_001.jpg")
    id3 = mod.compute_doc_id("my-bucket", "incoming/invoice/INV_002.jpg")
    assert len(id1) == 16
    assert id1 == id2
    assert id1 != id3


def test_parse_expense_deduplicates_highest_confidence_and_extracts_items():
    mod = load_process_module()
    resp = {
        "ExpenseDocuments": [
            {
                "SummaryFields": [
                    {"Type": {"Text": "VENDOR_NAME"}, "ValueDetection": {"Text": "Low Conf Corp", "Confidence": 75.0}},
                    {"Type": {"Text": "VENDOR_NAME"}, "ValueDetection": {"Text": "Acme Cloud Inc", "Confidence": 98.4}},
                    {"Type": {"Text": "OTHER"}, "ValueDetection": {"Text": "Ignored", "Confidence": 99.0}},
                    {"Type": {"Text": "TOTAL"}, "ValueDetection": {"Text": "$120.50", "Confidence": 96.2}},
                ],
                "LineItemGroups": [
                    {
                        "LineItems": [
                            {
                                "LineItemExpenseFields": [
                                    {"Type": {"Text": "ITEM"}, "ValueDetection": {"Text": "Compute", "Confidence": 95.0}},
                                    {"Type": {"Text": "PRICE"}, "ValueDetection": {"Text": "120.50", "Confidence": 94.0}},
                                ]
                            }
                        ]
                    }
                ],
            }
        ]
    }
    fields, items, confs = mod.parse_expense(resp)
    assert fields["VENDOR_NAME"]["value"] == "Acme Cloud Inc"
    assert fields["VENDOR_NAME"]["confidence"] == 98.4
    assert "OTHER" not in fields
    assert len(items) == 1 and items[0]["ITEM"] == "Compute"
    assert len(confs) == 4


def test_parse_forms_extracts_kv_checkbox_and_table():
    mod = load_process_module()
    resp = {
        "Blocks": [
            {
                "Id": "k1", "BlockType": "KEY_VALUE_SET", "EntityTypes": ["KEY"], "Confidence": 97.0,
                "Relationships": [
                    {"Type": "CHILD", "Ids": ["w1", "w2"]},
                    {"Type": "VALUE", "Ids": ["v1"]},
                ],
            },
            {"Id": "w1", "BlockType": "WORD", "Text": "Urgent", "Confidence": 98.0},
            {"Id": "w2", "BlockType": "WORD", "Text": "Request:", "Confidence": 96.0},
            {
                "Id": "v1", "BlockType": "KEY_VALUE_SET", "EntityTypes": ["VALUE"], "Confidence": 95.0,
                "Relationships": [{"Type": "CHILD", "Ids": ["cb1"]}],
            },
            {"Id": "cb1", "BlockType": "SELECTION_ELEMENT", "SelectionStatus": "SELECTED", "Confidence": 93.5},
            {
                "Id": "t1", "BlockType": "TABLE", "Confidence": 99.0,
                "Relationships": [{"Type": "CHILD", "Ids": ["c1", "c2"]}],
            },
            {
                "Id": "c1", "BlockType": "CELL", "RowIndex": 1, "ColumnIndex": 1, "Confidence": 97.0,
                "Relationships": [{"Type": "CHILD", "Ids": ["cw1"]}],
            },
            {"Id": "cw1", "BlockType": "WORD", "Text": "Resource", "Confidence": 97.0},
            {
                "Id": "c2", "BlockType": "CELL", "RowIndex": 1, "ColumnIndex": 2, "Confidence": 96.0,
                "Relationships": [{"Type": "CHILD", "Ids": ["cw2"]}],
            },
            {"Id": "cw2", "BlockType": "WORD", "Text": "Qty", "Confidence": 96.0},
        ]
    }
    fields, items, confs = mod.parse_forms(resp)
    assert fields["Urgent Request"]["value"] == "SELECTED"
    assert fields["Urgent Request"]["confidence"] == 93.5
    assert items == [{"table_index": 0, "rows": [["Resource", "Qty"]]}]
    assert len(confs) == 3


def test_quality_gate_3_tiers():
    mod = load_process_module()

    # Tier pass: all required fields present, avg >= 90, min >= 82
    clean_fields = {
        "VENDOR_NAME": {"value": "Acme", "confidence": 98.0},
        "INVOICE_RECEIPT_ID": {"value": "INV-1", "confidence": 95.0},
        "INVOICE_RECEIPT_DATE": {"value": "11/26/2026", "confidence": 94.0},
        "TOTAL": {"value": "100.00", "confidence": 93.0},
    }
    _, _, low, missing, reasons, needs_review = mod.evaluate_quality_gate(
        "invoice", clean_fields, [98.0, 95.0, 94.0, 93.0]
    )
    assert not needs_review
    assert not low and not missing and not reasons

    # Tier 1 fail: missing TOTAL even though avg confidence is 99%
    missing_total = {k: v for k, v in clean_fields.items() if k != "TOTAL"}
    _, _, _, missing, reasons, needs_review = mod.evaluate_quality_gate(
        "invoice", missing_total, [99.0, 99.0, 99.0]
    )
    assert needs_review is True
    assert "total" in missing

    # Tier 3 fail: single field below 82% even though avg >= 90%
    low_one = dict(clean_fields)
    low_one["TOTAL"] = {"value": "100.00", "confidence": 78.5}
    _, _, low, _, reasons, needs_review = mod.evaluate_quality_gate(
        "invoice", low_one, [99.0, 99.0, 99.0, 78.5]
    )
    assert needs_review is True
    assert "TOTAL" in low

    # Tier 3 detail check: receipt summary fields all >= 95% (avg >= 90%), but one LineItem < 82%
    _, min_c, low_li, _, reasons_li, needs_review_li = mod.evaluate_quality_gate(
        "receipt",
        clean_fields,
        [98.0, 97.0, 96.0, 95.0, 62.78],
        detail_confs={"LineItem[1].ITEM": 95.0, "LineItem[1].PRICE": 62.78},
    )
    assert needs_review_li is True
    assert min_c == 62.78
    assert "LineItem[1].PRICE" in low_li
    assert any("LineItem[1].PRICE" in r for r in reasons_li)

    # Arithmetic check: SUBTOTAL (80.00) + TAX (8.00) != TOTAL (98.00) despite 99% confidence
    arith_fields = dict(clean_fields)
    arith_fields["SUBTOTAL"] = {"value": "$80.00", "confidence": 99.0}
    arith_fields["TAX"] = {"value": "$8.00", "confidence": 99.0}
    arith_fields["TOTAL"] = {"value": "$98.00", "confidence": 99.0}
    _, _, _, _, reasons_ar, needs_review_ar = mod.evaluate_quality_gate(
        "invoice", arith_fields, [99.0, 99.0, 99.0, 99.0, 99.0, 99.0]
    )
    assert needs_review_ar is True
    assert any("Arithmetic mismatch" in r for r in reasons_ar)


def test_handler_skips_exports_and_writes_decimal_only_and_alerts_on_review():
    mod = load_process_module()
    mod.TOPIC_ARN = "arn:aws:sns:us-east-1:123456789012:textract-manual-review"
    mod.textract = MagicMock()
    mod.table = MagicMock()
    mod.sns = MagicMock()
    mod.cloudwatch = MagicMock()

    mod.textract.analyze_expense.return_value = {
        "ExpenseDocuments": [
            {
                "SummaryFields": [
                    {"Type": {"Text": "VENDOR_NAME"}, "ValueDetection": {"Text": "Blurry Corp", "Confidence": 72.1}},
                    {"Type": {"Text": "INVOICE_RECEIPT_ID"}, "ValueDetection": {"Text": "INV-022", "Confidence": 80.5}},
                    {"Type": {"Text": "INVOICE_RECEIPT_DATE"}, "ValueDetection": {"Text": "11/01/2026", "Confidence": 85.0}},
                    {"Type": {"Text": "TOTAL"}, "ValueDetection": {"Text": "$50.00", "Confidence": 79.0}},
                ],
                "LineItemGroups": [],
            }
        ]
    }

    event = {
        "Records": [
            {"s3": {"bucket": {"name": "test-bucket"}, "object": {"key": "exports/2026/documents.csv"}}},
            {"s3": {"bucket": {"name": "test-bucket"}, "object": {"key": "incoming/invoice/INV_022.jpg"}}},
        ]
    }

    res = mod.handler(event, None)
    assert res["processed_count"] == 1
    assert res["documents"][0]["status"] == "NEEDS_REVIEW"

    # DynamoDB item must contain zero Python floats (all Decimal)
    written_item = mod.table.put_item.call_args.kwargs["Item"]
    assert_no_floats(written_item)
    assert isinstance(written_item["avg_confidence"], Decimal)
    assert written_item["needs_review"] is True

    # SNS alert & CloudWatch metrics must have been called once
    mod.sns.publish.assert_called_once()
    mod.cloudwatch.put_metric_data.assert_called_once()


def test_handler_marks_failed_on_textract_exception():
    mod = load_process_module()
    mod.textract = MagicMock()
    mod.textract.analyze_expense.side_effect = RuntimeError("Textract throttled")
    mod.table = MagicMock()
    mod.sns = MagicMock()
    mod.cloudwatch = MagicMock()

    event = {
        "Records": [
            {"s3": {"bucket": {"name": "b"}, "object": {"key": "incoming/receipt/RCP_001.jpg"}}}
        ]
    }
    with pytest.raises(RuntimeError):
        mod.handler(event, None)

    written_item = mod.table.put_item.call_args.kwargs["Item"]
    assert written_item["status"] == "FAILED"
    assert written_item["needs_review"] is True
    metric_data = mod.cloudwatch.put_metric_data.call_args.kwargs["MetricData"]
    failed_metric = next(m for m in metric_data if m["MetricName"] == "DocumentsFailed")
    assert failed_metric["Value"] == 1
