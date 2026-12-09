"""Render high-resolution system architecture diagram to docs/architecture.png."""

import pathlib
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch


def draw_box(ax, x, y, w, h, title, body, fc, ec, title_color="#0f172a", body_color="#334155"):
    box = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.06,rounding_size=0.14",
        facecolor=fc,
        edgecolor=ec,
        linewidth=1.8,
        zorder=3,
    )
    ax.add_patch(box)
    ax.text(
        x + w / 2,
        y + h - 0.16,
        title,
        ha="center",
        va="top",
        fontsize=10.0,
        fontweight="bold",
        color=title_color,
        zorder=4,
    )
    ax.text(
        x + w / 2,
        y + h - 0.50,
        body,
        ha="center",
        va="top",
        fontsize=8.3,
        color=body_color,
        linespacing=1.35,
        zorder=4,
    )


def draw_group(ax, x, y, w, h, label, fc, ec, label_color):
    grp = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.06,rounding_size=0.18",
        facecolor=fc,
        edgecolor=ec,
        linewidth=1.4,
        linestyle="--",
        zorder=1,
    )
    ax.add_patch(grp)
    ax.text(
        x + 0.18,
        y + h - 0.08,
        label,
        ha="left",
        va="top",
        fontsize=9.2,
        fontweight="bold",
        color=label_color,
        zorder=2,
    )


def draw_arrow(ax, p1, p2, label="", color="#475569", ls="-", rad=0.0, label_pos=None):
    arr = FancyArrowPatch(
        p1,
        p2,
        connectionstyle=f"arc3,rad={rad}",
        arrowstyle="-|>,head_length=7,head_width=4.5",
        linewidth=1.6,
        linestyle=ls,
        color=color,
        zorder=5,
    )
    ax.add_patch(arr)
    if label:
        if label_pos is None:
            mx = (p1[0] + p2[0]) / 2
            my = (p1[1] + p2[1]) / 2
        else:
            mx, my = label_pos
        ax.text(
            mx,
            my,
            label,
            ha="center",
            va="center",
            fontsize=7.8,
            fontweight="bold",
            color=color,
            bbox=dict(boxstyle="round,pad=0.14", fc="white", ec="#e2e8f0", alpha=0.95),
            zorder=6,
        )


def main():
    fig, ax = plt.subplots(figsize=(18.5, 11.2), dpi=180)
    ax.set_xlim(0, 18.5)
    ax.set_ylim(0, 11.2)
    ax.axis("off")
    fig.patch.set_facecolor("#f8fafc")

    # Header banner
    ax.text(
        9.25,
        10.78,
        "Digitizing Invoices & Forms with Amazon Textract — Production Architecture",
        ha="center",
        va="center",
        fontsize=15.5,
        fontweight="bold",
        color="#0f172a",
    )
    ax.text(
        9.25,
        10.38,
        "AWS Academy Learner Lab (us-east-1 | IAM Role: LabRole)  •  3-Tier Quality Gate  •  Dual KMS CMKs  •  66-Doc Eval  •  DynamoDB PITR DR Drill",
        ha="center",
        va="center",
        fontsize=9.6,
        color="#475569",
    )

    # Layer 1: Local / Client
    draw_group(ax, 0.35, 0.85, 3.30, 9.10, "1. Local Tooling & Evaluation", "#eff6ff", "#93c5fd", "#1d4ed8")
    draw_box(
        ax, 0.60, 7.15, 2.80, 2.25,
        "Synthetic Dataset Generator",
        "eval/generate_samples.py\n66 English Docs (0% PII)\n22 Invoices • 22 Receipts • 22 Forms\n2-3 Layouts + 12 Heavy-Noise\n+ eval/ground_truth/*.json",
        "#ffffff", "#3b82f6"
    )
    draw_box(
        ax, 0.60, 4.15, 2.80, 2.15,
        "Accuracy Evaluator",
        "eval/evaluate.py\nPer-Field Precision / Recall / F1\nDecimal & ISO Date Norm.\nQuality Gate Catch Rate Matrix\n-> eval/results/per_field_metrics.csv",
        "#ffffff", "#3b82f6"
    )
    draw_box(
        ax, 0.60, 1.20, 2.80, 2.05,
        "Admin / Reviewer",
        "Receives SNS Email Alerts\nReviews NEEDS_REVIEW Docs\nRuns S3 Security Tests,\nPITR DR Drill & Cost Audit",
        "#ffffff", "#2563eb"
    )

    # AWS Cloud Container
    draw_group(ax, 4.05, 0.85, 14.10, 9.10, "AWS Cloud (Region: us-east-1  |  IAM Role: LabRole  |  Tags: Project=DocDigitize-Textract, Owner=24110246)", "#ffffff", "#cbd5e1", "#334155")

    # Layer 2: Security & KMS (Top strip inside AWS)
    draw_group(ax, 4.35, 7.80, 13.50, 1.65, "2. Security & Blast-Radius Isolation (AWS KMS — Annual Auto-Rotation Enabled)", "#fef2f2", "#fca5a5", "#b91c1c")
    draw_box(
        ax, 4.60, 7.98, 5.95, 1.02,
        "KMS CMK #1: alias/docdigitize-s3",
        "Dedicated S3 Encryption Key • Bucket Key Enabled (reduces KMS API calls by ~99%)",
        "#ffffff", "#dc2626", title_color="#991b1b"
    )
    draw_box(
        ax, 11.45, 7.98, 6.15, 1.02,
        "KMS CMK #2: alias/docdigitize-ddb",
        "Dedicated DynamoDB Key • Key Policy grants LabRole kms:CreateGrant (AWSResource)",
        "#ffffff", "#dc2626", title_color="#991b1b"
    )

    # Layer 3: S3 Storage
    draw_group(ax, 4.35, 4.25, 3.65, 3.10, "3. Encrypted Storage", "#ecfdf5", "#6ee7b7", "#047857")
    draw_box(
        ax, 4.60, 4.48, 3.15, 2.40,
        "Amazon S3 Bucket",
        "Block Public Access = ON\n4-Layer Deny Policy:\nNo-TLS / No-KMS / AES256 / Wrong Key\n\nincoming/{invoice,receipt,form}/\nexports/ (Lifecycle: 30d / 14d)",
        "#ffffff", "#059669", title_color="#065f46"
    )

    # Layer 4: Serverless Compute & AI
    draw_group(ax, 8.40, 4.25, 4.75, 3.10, "4. Serverless Pipeline & AI/ML", "#fffbeb", "#fcd34d", "#b45309")
    draw_box(
        ax, 8.65, 5.75, 4.25, 1.13,
        "Lambda: docdigitize-process-document",
        "Sync Textract Router • Idempotent doc_id (SHA-256)\n3-Tier Quality Gate (Required, Avg>=90%, Field>=82%)",
        "#ffffff", "#d97706", title_color="#92400e"
    )
    draw_box(
        ax, 8.65, 4.48, 4.25, 0.96,
        "Amazon Textract (Sync APIs)",
        "AnalyzeExpense (invoice, receipt)\nAnalyzeDocument FORMS+TABLES (form + checkboxes)",
        "#ffffff", "#f59e0b", title_color="#92400e"
    )

    # Layer 5: DynamoDB & DR
    draw_group(ax, 13.55, 4.05, 4.30, 3.30, "5. Database & PITR DR", "#f5f3ff", "#c4b5fd", "#6d28d9")
    draw_box(
        ax, 13.80, 5.72, 3.80, 1.18,
        "DynamoDB: Documents",
        "PAY_PER_REQUEST • CMK Encrypted\nGSI: status-processed_at-index\nPITR (35d) • TTL (expires_at 90d)",
        "#ffffff", "#7c3aed", title_color="#5b21b6"
    )
    draw_box(
        ax, 13.80, 4.24, 3.80, 1.08,
        "DynamoDB: Documents-restored",
        "PITR Drill Target (CMK Override)\n100% SHA-256 Integrity Verified\nMeasured Actual RPO & RTO",
        "#ffffff", "#8b5cf6", title_color="#5b21b6"
    )

    # Layer 6: Export, Monitoring & Alerts (Bottom inside AWS)
    draw_group(ax, 4.35, 1.15, 13.50, 2.35, "6. CSV Reporting, Quality Monitoring & Alerting", "#f0f9ff", "#7dd3fc", "#0369a1")
    draw_box(
        ax, 4.60, 1.35, 3.80, 1.65,
        "Lambda: docdigitize-export-csv",
        "Paginated DynamoDB Scan\nOutputs 3 CSVs + quality_summary.json\nExplicit SSE-KMS + CMK PutObject\nCloudWatch Logs Retention: 14 days",
        "#ffffff", "#0284c7", title_color="#075985"
    )
    draw_box(
        ax, 8.95, 1.35, 4.30, 1.65,
        "Amazon CloudWatch",
        "Namespace: DocDigitize\nDashboard Metric Math: Manual Review %\nAlarms: DocumentsFailed >= 1\n& ManualReviewRate > 35%",
        "#ffffff", "#0284c7", title_color="#075985"
    )
    draw_box(
        ax, 13.80, 1.35, 3.80, 1.65,
        "Amazon SNS Topic",
        "textract-manual-review\nInstant Alert on NEEDS_REVIEW\n+ CloudWatch Alarm Escalations\nEmail Subscription Confirmed",
        "#ffffff", "#e11d48", title_color="#9f1239"
    )

    # --- Clean non-overlapping Arrows ---
    # 1. Local Generator -> S3
    draw_arrow(ax, (3.46, 7.80), (4.54, 6.25), "HTTPS + SSE-KMS", color="#059669", rad=-0.10, label_pos=(3.85, 7.15))

    # 2. S3 <-> KMS S3
    draw_arrow(ax, (6.17, 6.94), (6.17, 7.92), "Encrypt / Decrypt", color="#dc2626", ls="--", label_pos=(6.17, 7.56))

    # 3. DDB <-> KMS DDB
    draw_arrow(ax, (15.70, 6.96), (15.70, 7.92), "CMK + Grants", color="#dc2626", ls="--", label_pos=(15.70, 7.56))

    # 4. S3 -> Process Lambda
    draw_arrow(ax, (7.81, 6.30), (8.59, 6.30), "incoming/*", color="#d97706", label_pos=(8.20, 6.56))

    # 5. Process Lambda <-> Textract
    draw_arrow(ax, (10.55, 5.69), (10.55, 5.50), "", color="#d97706")
    draw_arrow(ax, (10.95, 5.50), (10.95, 5.69), "", color="#d97706")

    # 6. Process Lambda -> DDB
    draw_arrow(ax, (12.96, 6.30), (13.74, 6.30), "PutItem", color="#7c3aed", label_pos=(13.35, 6.56))

    # 7. DDB -> DDB Restored (PITR)
    draw_arrow(ax, (15.70, 5.66), (15.70, 5.38), "PITR", color="#7c3aed", ls="--", label_pos=(16.18, 5.52))

    # 8. Process Lambda -> CloudWatch (routed cleanly down through channel)
    draw_arrow(ax, (11.10, 4.42), (11.10, 3.06), "PutMetricData", color="#0284c7", label_pos=(11.10, 3.76))

    # 9. Process Lambda -> SNS (routed cleanly between Layer 4 and Layer 5)
    draw_arrow(ax, (12.75, 5.69), (14.40, 3.06), "NEEDS_REVIEW", color="#e11d48", rad=0.14, label_pos=(13.35, 3.80))

    # 10. CloudWatch -> SNS
    draw_arrow(ax, (13.31, 2.18), (13.74, 2.18), "Alarm", color="#e11d48", label_pos=(13.52, 2.45))

    # 11. DDB -> Export Lambda (routed cleanly through horizontal channel y=3.75 between Layers 3-5 and Layer 6)
    ax.plot([13.74, 13.40, 13.40, 7.65, 7.65], [5.95, 5.95, 3.92, 3.92, 3.12], color="#0284c7", lw=1.6, zorder=5)
    draw_arrow(ax, (7.65, 3.20), (7.65, 3.06), "", color="#0284c7")
    ax.text(
        9.45, 3.92, "Paginated Scan (Documents)",
        ha="center", va="center", fontsize=7.8, fontweight="bold", color="#0284c7",
        bbox=dict(boxstyle="round,pad=0.14", fc="white", ec="#bae6fd", alpha=0.95), zorder=6
    )

    # 12. Export Lambda -> S3
    draw_arrow(ax, (6.17, 3.06), (6.17, 4.42), "exports/ (SSE-KMS)", color="#059669", label_pos=(6.17, 3.76))

    # 13. DDB -> Local Evaluator (cleanly routed underneath Layer 3-5 along y=3.68 -> left to Evaluator)
    ax.plot([13.74, 13.25, 13.25, 3.85, 3.85, 3.46], [4.75, 4.75, 3.60, 3.60, 5.15, 5.15], color="#2563eb", lw=1.5, ls=":", zorder=5)
    draw_arrow(ax, (3.56, 5.15), (3.46, 5.15), "", color="#2563eb", ls=":")
    ax.text(
        3.85, 4.35, "Scan DDB\nfor Eval",
        ha="center", va="center", fontsize=7.6, fontweight="bold", color="#2563eb",
        bbox=dict(boxstyle="round,pad=0.14", fc="white", ec="#bfdbfe", alpha=0.95), zorder=6
    )

    # 14. SNS -> Admin (routed cleanly below Layer 6 along bottom corridor y=0.45!)
    ax.plot([15.70, 15.70, 2.00, 2.00], [1.29, 0.48, 0.48, 1.14], color="#e11d48", lw=1.6, zorder=5)
    draw_arrow(ax, (2.00, 1.02), (2.00, 1.14), "", color="#e11d48")
    ax.text(
        9.25, 0.48, "SNS Email Alerts (Manual Review Required & CloudWatch Alarms)",
        ha="center", va="center", fontsize=8.2, fontweight="bold", color="#e11d48",
        bbox=dict(boxstyle="round,pad=0.16", fc="white", ec="#fecdd3", alpha=0.98), zorder=6
    )

    out_path = pathlib.Path("docs/architecture.png")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout(pad=0.25)
    plt.savefig(out_path, dpi=180, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"Saved architecture diagram -> {out_path}")


if __name__ == "__main__":
    main()
