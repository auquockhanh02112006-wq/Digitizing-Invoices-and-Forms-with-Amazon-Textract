"""Generate 66 synthetic English documents (22 invoices, 22 receipts, 22 forms) + ground truth.

Zero real PII (all data synthesized via Faker('en_US') with fixed seed 2026).
Includes 2-3 layout variations per document type and deliberate scan degradation
on the last 4 samples of each category (12/66 = 18.2%) to exercise NEEDS_REVIEW.
"""

import json
import os
import pathlib
import random
from faker import Faker
from PIL import Image, ImageDraw, ImageFilter, ImageFont

fake = Faker("en_US")
Faker.seed(2026)
random.seed(2026)


def load_font(size: int, bold: bool = False):
    candidates = (
        [
            "C:/Windows/Fonts/arialbd.ttf",
            "C:/Windows/Fonts/calibrib.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "DejaVuSans-Bold.ttf",
        ]
        if bold
        else []
    ) + [
        "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/calibri.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "DejaVuSans.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


FONT_TITLE = load_font(28, bold=True)
FONT_SUBTITLE = load_font(22, bold=True)
FONT_BODY = load_font(20)
FONT_SMALL = load_font(18)

GT_DIR = pathlib.Path("eval/ground_truth")
GT_DIR.mkdir(parents=True, exist_ok=True)


def apply_scan_effect(img: Image.Image, heavy_noise: bool) -> Image.Image:
    if heavy_noise:
        angle = random.choice([random.uniform(-4.5, -2.5), random.uniform(2.5, 4.5)])
        blur = random.uniform(2.0, 2.8)
        # Slightly lower contrast on heavy-noise scans to realistically test OCR confidence drops
        out = img.rotate(angle, fillcolor="white", expand=False)
        out = out.filter(ImageFilter.GaussianBlur(blur))
        return out
    angle = random.uniform(-1.0, 1.0)
    blur = random.uniform(0.1, 0.45)
    return img.rotate(angle, fillcolor="white", expand=False).filter(
        ImageFilter.GaussianBlur(blur)
    )


def generate_invoices(count: int = 22):
    out_dir = pathlib.Path("samples/invoice")
    out_dir.mkdir(parents=True, exist_ok=True)
    layouts = ["standard", "boxed_banner", "two_column_tax"]

    for i in range(1, count + 1):
        heavy = i > (count - 4)
        layout = layouts[(i - 1) % len(layouts)]
        items = [
            (
                fake.bs().split()[0].title() + " Cloud Service",
                random.randint(1, 5),
                round(random.uniform(25, 250), 2),
            )
            for _ in range(random.randint(2, 4))
        ]
        subtotal = round(sum(q * p for _, q, p in items), 2)
        tax = round(subtotal * 0.10, 2)
        total = round(subtotal + tax, 2)

        truth = {
            "VENDOR_NAME": fake.company(),
            "INVOICE_RECEIPT_ID": f"INV-2026-{i:03d}",
            "INVOICE_RECEIPT_DATE": fake.date_between("-60d", "today").strftime(
                "%m/%d/%Y"
            ),
            "SUBTOTAL": f"{subtotal:.2f}",
            "TAX": f"{tax:.2f}",
            "TOTAL": f"{total:.2f}",
        }

        img = Image.new("RGB", (980, 1180), "white")
        d = ImageDraw.Draw(img)

        if layout == "standard":
            d.text((60, 45), truth["VENDOR_NAME"], fill="black", font=FONT_TITLE)
            d.text((760, 45), "INVOICE", fill="black", font=FONT_TITLE)
            d.line((60, 92, 920, 92), fill="black", width=2)
            d.text((60, 112), f"Invoice No: {truth['INVOICE_RECEIPT_ID']}", fill="black", font=FONT_BODY)
            d.text((60, 148), f"Invoice Date: {truth['INVOICE_RECEIPT_DATE']}", fill="black", font=FONT_BODY)
            d.text((60, 184), f"Bill To: {fake.name()} (Synthetic Corp)", fill="black", font=FONT_BODY)
        elif layout == "boxed_banner":
            d.rectangle((50, 35, 930, 105), fill="#f0f0f0", outline="black", width=2)
            d.text((70, 52), truth["VENDOR_NAME"], fill="black", font=FONT_TITLE)
            d.text((690, 52), "SALES INVOICE", fill="black", font=FONT_SUBTITLE)
            d.text((60, 128), f"Invoice Number: {truth['INVOICE_RECEIPT_ID']}", fill="black", font=FONT_BODY)
            d.text((540, 128), f"Date Issued: {truth['INVOICE_RECEIPT_DATE']}", fill="black", font=FONT_BODY)
            d.text((60, 168), f"Customer: {fake.name()} - Demo Division", fill="black", font=FONT_BODY)
        else:
            d.text((60, 45), truth["VENDOR_NAME"], fill="black", font=FONT_TITLE)
            d.text((60, 86), f"{fake.city()}, {fake.state_abbr()} {fake.zipcode()}", fill="black", font=FONT_SMALL)
            d.rectangle((560, 40, 920, 145), outline="black", width=2)
            d.text((580, 52), "TAX INVOICE", fill="black", font=FONT_SUBTITLE)
            d.text((580, 84), f"Invoice #: {truth['INVOICE_RECEIPT_ID']}", fill="black", font=FONT_BODY)
            d.text((580, 112), f"Date: {truth['INVOICE_RECEIPT_DATE']}", fill="black", font=FONT_BODY)
            d.text((60, 165), f"Bill To: {fake.name()} (Sandbox LLC)", fill="black", font=FONT_BODY)

        # Clean column-aligned line items table
        y = 255
        d.text((60, y), "Item Description", fill="black", font=FONT_SUBTITLE)
        d.text((480, y), "Qty", fill="black", font=FONT_SUBTITLE)
        d.text((590, y), "Unit Price", fill="black", font=FONT_SUBTITLE)
        d.text((770, y), "Amount", fill="black", font=FONT_SUBTITLE)
        d.line((60, y + 32, 920, y + 32), fill="black", width=2)
        y += 48

        for desc, qty, price in items:
            d.text((60, y), desc, fill="black", font=FONT_BODY)
            d.text((490, y), str(qty), fill="black", font=FONT_BODY)
            d.text((595, y), f"${price:8.2f}", fill="black", font=FONT_BODY)
            d.text((770, y), f"${qty * price:8.2f}", fill="black", font=FONT_BODY)
            y += 42

        d.line((60, y + 10, 920, y + 10), fill="black", width=1)
        y += 40
        totals_labels = [
            ("Subtotal", "SUBTOTAL"),
            ("Tax (10%)", "TAX"),
            ("Total Due", "TOTAL"),
        ]
        for lbl, k in totals_labels:
            font_use = FONT_SUBTITLE if k == "TOTAL" else FONT_BODY
            d.text((550, y), f"{lbl}:", fill="black", font=font_use)
            d.text((755, y), f"${truth[k]}", fill="black", font=font_use)
            y += 42

        fname = f"INV_{i:03d}.jpg"
        apply_scan_effect(img, heavy).save(out_dir / fname, quality=35 if heavy else 88)
        (GT_DIR / f"{fname}.json").write_text(
            json.dumps(
                {
                    "file": fname,
                    "doc_type": "invoice",
                    "layout": layout,
                    "heavy_noise": heavy,
                    "fields": truth,
                },
                indent=2,
            ),
            encoding="utf-8",
        )


def generate_receipts(count: int = 22):
    out_dir = pathlib.Path("samples/receipt")
    out_dir.mkdir(parents=True, exist_ok=True)
    layouts = ["thermal_classic", "bordered_retail"]

    for i in range(1, count + 1):
        heavy = i > (count - 4)
        layout = layouts[(i - 1) % len(layouts)]
        items = [
            (fake.word().title() + " Pack", 1, round(random.uniform(4, 45), 2))
            for _ in range(3)
        ]
        subtotal = round(sum(q * p for _, q, p in items), 2)
        tax = round(subtotal * 0.08, 2)
        total = round(subtotal + tax, 2)

        truth = {
            "VENDOR_NAME": fake.company() + " Mart",
            "INVOICE_RECEIPT_ID": f"RCP-{9000 + i}",
            "INVOICE_RECEIPT_DATE": fake.date_between("-30d", "today").strftime(
                "%m/%d/%Y"
            ),
            "SUBTOTAL": f"{subtotal:.2f}",
            "TAX": f"{tax:.2f}",
            "TOTAL": f"{total:.2f}",
        }

        img = Image.new("RGB", (720, 960), "white")
        d = ImageDraw.Draw(img)

        if layout == "thermal_classic":
            d.text((90, 45), truth["VENDOR_NAME"], fill="black", font=FONT_TITLE)
            d.text((90, 90), "RETAIL SALES RECEIPT", fill="black", font=FONT_SMALL)
            d.text((80, 132), f"Receipt #: {truth['INVOICE_RECEIPT_ID']}", fill="black", font=FONT_BODY)
            d.text((80, 168), f"Date: {truth['INVOICE_RECEIPT_DATE']}", fill="black", font=FONT_BODY)
            d.line((80, 210, 640, 210), fill="black", width=2)
            y = 230
        else:
            d.rectangle((60, 35, 660, 115), outline="black", width=2)
            d.text((85, 55), truth["VENDOR_NAME"], fill="black", font=FONT_TITLE)
            d.text((80, 138), f"Receipt No: {truth['INVOICE_RECEIPT_ID']}", fill="black", font=FONT_BODY)
            d.text((400, 138), f"Date: {truth['INVOICE_RECEIPT_DATE']}", fill="black", font=FONT_BODY)
            d.line((80, 182, 640, 182), fill="black", width=2)
            y = 205

        for desc, _, price in items:
            d.text((80, y), desc, fill="black", font=FONT_BODY)
            d.text((500, y), f"${price:7.2f}", fill="black", font=FONT_BODY)
            y += 40

        d.line((80, y + 12, 640, y + 12), fill="black", width=2)
        y += 36
        summary_rows = (
            [("Subtotal", "SUBTOTAL"), ("Sales Tax", "TAX"), ("Total Paid", "TOTAL")]
            if layout == "thermal_classic"
            else [("Sub-Total", "SUBTOTAL"), ("Tax (8%)", "TAX"), ("TOTAL", "TOTAL")]
        )
        for lbl, k in summary_rows:
            font_use = FONT_SUBTITLE if k == "TOTAL" else FONT_BODY
            d.text((280, y), f"{lbl}:", fill="black", font=font_use)
            d.text((490, y), f"${truth[k]}", fill="black", font=font_use)
            y += 40

        d.text((190, y + 40), "Thank you for your business!", fill="black", font=FONT_SMALL)

        fname = f"RCP_{i:03d}.jpg"
        apply_scan_effect(img, heavy).save(out_dir / fname, quality=35 if heavy else 88)
        (GT_DIR / f"{fname}.json").write_text(
            json.dumps(
                {
                    "file": fname,
                    "doc_type": "receipt",
                    "layout": layout,
                    "heavy_noise": heavy,
                    "fields": truth,
                },
                indent=2,
            ),
            encoding="utf-8",
        )


def generate_forms(count: int = 22):
    out_dir = pathlib.Path("samples/form")
    out_dir.mkdir(parents=True, exist_ok=True)
    depts = ["Cloud Engineering", "Finance Ops", "AI Research", "Security Audit"]
    layouts = ["equipment_requisition", "cloud_access_request"]

    for i in range(1, count + 1):
        heavy = i > (count - 4)
        layout = layouts[(i - 1) % len(layouts)]
        urgent = i % 2 == 0
        truth = {
            "Full Name": fake.name(),
            "Applicant ID": f"EMP-{202600 + i}",
            "Department": random.choice(depts),
            "Request Date": fake.date_between("-45d", "today").strftime("%m/%d/%Y"),
            "Estimated Budget": f"{round(random.uniform(200, 3000), 2):.2f}",
            "Urgent Request": "SELECTED" if urgent else "NOT_SELECTED",
        }

        img = Image.new("RGB", (980, 1180), "white")
        d = ImageDraw.Draw(img)

        if layout == "equipment_requisition":
            d.text((60, 48), "EQUIPMENT & RESOURCE REQUISITION FORM", fill="black", font=FONT_TITLE)
            d.line((60, 92, 900, 92), fill="black", width=2)
            y = 128
        else:
            d.rectangle((50, 36, 910, 102), fill="#f2f4f8", outline="black", width=2)
            d.text((75, 52), "CLOUD INFRASTRUCTURE REQUEST FORM", fill="black", font=FONT_TITLE)
            y = 136

        for k in [
            "Full Name",
            "Applicant ID",
            "Department",
            "Request Date",
            "Estimated Budget",
        ]:
            d.text((60, y + 4), f"{k}:", fill="black", font=FONT_BODY)
            d.rectangle((310, y - 4, 880, y + 36), outline="black", width=2)
            display_val = f"${truth[k]}" if k == "Estimated Budget" else truth[k]
            d.text((326, y + 4), display_val, fill="black", font=FONT_BODY)
            y += 64

        # Genuine checkbox so Textract AnalyzeDocument detects SELECTION_ELEMENT
        d.text((60, y + 6), "Urgent Request:", fill="black", font=FONT_BODY)
        d.rectangle((310, y, 344, y + 34), outline="black", width=2)
        if urgent:
            d.line((315, y + 5, 339, y + 29), fill="black", width=3)
            d.line((339, y + 5, 315, y + 29), fill="black", width=3)

        # Attached structured table to exercise FeatureTypes=['TABLES']
        y += 88
        d.text((60, y - 34), "Requested Resources Schedule:", fill="black", font=FONT_SUBTITLE)
        headers = ["Resource Item", "Quantity", "Purpose"]
        rows = (
            [
                headers,
                ["GPU Compute Quota", "2", "Model Evaluation"],
                ["Encrypted Storage", "1", "Artifact Backup"],
            ]
            if layout == "equipment_requisition"
            else [
                headers,
                ["KMS Dedicated Key", "2", "S3 & DDB Encryption"],
                ["CloudWatch Dashboard", "1", "Quality Monitoring"],
            ]
        )
        col_x = [60, 400, 560, 880]
        for r_idx, row in enumerate(rows):
            ry = y + r_idx * 48
            for c_idx, cell_val in enumerate(row):
                fill_bg = "#f0f0f0" if r_idx == 0 else "white"
                d.rectangle(
                    (col_x[c_idx], ry, col_x[c_idx + 1], ry + 48),
                    fill=fill_bg,
                    outline="black",
                    width=2,
                )
                cell_font = FONT_SUBTITLE if r_idx == 0 else FONT_BODY
                d.text((col_x[c_idx] + 12, ry + 11), cell_val, fill="black", font=cell_font)

        fname = f"FRM_{i:03d}.png"
        apply_scan_effect(img, heavy).save(out_dir / fname)
        (GT_DIR / f"{fname}.json").write_text(
            json.dumps(
                {
                    "file": fname,
                    "doc_type": "form",
                    "layout": layout,
                    "heavy_noise": heavy,
                    "fields": truth,
                },
                indent=2,
            ),
            encoding="utf-8",
        )


def main():
    generate_invoices(22)
    generate_receipts(22)
    generate_forms(22)
    print(
        "Generated 66 synthetic documents (22 invoices, 22 receipts, 22 forms) + 66 ground-truth JSONs!"
    )


if __name__ == "__main__":
    main()
