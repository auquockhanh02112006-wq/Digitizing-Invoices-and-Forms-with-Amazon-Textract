"""Unit tests for eval/evaluate.py and generated 66-document dataset."""

import glob
import importlib.util
import json
import pathlib

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
EVAL_PATH = ROOT / "eval" / "evaluate.py"


def load_eval_module():
    spec = importlib.util.spec_from_file_location("evaluate_mod", EVAL_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_normalization_handles_currency_abbreviations_and_dates():
    mod = load_eval_module()
    assert mod.norm_val("TOTAL", "U.S. $1,234.50") == "1234.50"
    assert mod.norm_val("Estimated Budget", "$900") == "900.00"
    assert mod.norm_val("INVOICE_RECEIPT_DATE", "11/26/2026") == "2026-11-26"
    assert mod.norm_val("Request Date", "2026-11-26") == "2026-11-26"
    assert mod.norm_val("Request Date", "Nov 26, 2026") == "2026-11-26"
    assert mod.norm_val("VENDOR_NAME", "Acme, Inc.") == "acmeinc"


def test_evaluate_predictions_counts_fp_fn_and_gate_matrix():
    mod = load_eval_module()
    gt_records = [
        {
            "file": "INV_001.jpg",
            "doc_type": "invoice",
            "fields": {"VENDOR_NAME": "Acme Corp", "TOTAL": "100.00"},
        },
        {
            "file": "INV_002.jpg",
            "doc_type": "invoice",
            "fields": {"VENDOR_NAME": "Beta LLC", "TOTAL": "200.00"},
        },
    ]
    preds = {
        "INV_001.jpg": {
            "needs_review": False,
            "fields": {
                "VENDOR_NAME": {"value": "Acme Corp"},
                "TOTAL": {"value": "$100.00"},
            },
        },
        "INV_002.jpg": {
            "needs_review": True,
            "fields": {
                "VENDOR_NAME": {"value": "Wrong Name"},  # mismatch -> +1 FP, +1 FN
                # TOTAL missing -> +1 FN only
            },
        },
    }

    rows, macro, gate_matrix, catch_rate = mod.evaluate_predictions(gt_records, preds)
    by_field = {r["field"]: r for r in rows}

    assert by_field["VENDOR_NAME"]["tp"] == 1
    assert by_field["VENDOR_NAME"]["fp"] == 1
    assert by_field["VENDOR_NAME"]["fn"] == 1

    assert by_field["TOTAL"]["tp"] == 1
    assert by_field["TOTAL"]["fp"] == 0
    assert by_field["TOTAL"]["fn"] == 1

    assert gate_matrix == {
        "error_and_flagged": 1,
        "error_not_flagged": 0,
        "clean_and_flagged": 0,
        "clean_not_flagged": 1,
    }
    assert catch_rate == 100.0

    error_cases = mod.collect_error_cases(gt_records, preds)
    assert len(error_cases) == 1
    assert error_cases[0]["file"] == "INV_002.jpg"
    assert error_cases[0]["caught_by_quality_gate"] is True
    assert {m["field"]: m["error_type"] for m in error_cases[0]["mismatches"]} == {
        "VENDOR_NAME": "MISMATCH",
        "TOTAL": "MISSING",
    }


def test_generated_66_samples_and_ground_truth_integrity():
    gt_files = sorted(glob.glob(str(ROOT / "eval" / "ground_truth" / "*.json")))
    assert len(gt_files) == 66

    counts = {"invoice": 0, "receipt": 0, "form": 0}
    heavy_counts = {"invoice": 0, "receipt": 0, "form": 0}
    layouts = {"invoice": set(), "receipt": set(), "form": set()}

    for path in gt_files:
        data = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
        dtype = data["doc_type"]
        counts[dtype] += 1
        if data["heavy_noise"]:
            heavy_counts[dtype] += 1
        layouts[dtype].add(data["layout"])

        img_path = ROOT / "samples" / dtype / data["file"]
        assert img_path.exists(), f"Missing sample image: {img_path}"
        with Image.open(img_path) as im:
            assert im.width >= 700 and im.height >= 900

    assert counts == {"invoice": 22, "receipt": 22, "form": 22}
    assert heavy_counts == {"invoice": 4, "receipt": 4, "form": 4}
    assert len(layouts["invoice"]) == 3
    assert len(layouts["receipt"]) == 2
    assert len(layouts["form"]) == 2
