from __future__ import annotations

import base64
import io
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

PALETTE = ["#C8102E", "#333333", "#64748B", "#94A3B8", "#D9A441", "#A8B5A2"]


def render_chart_base64(spec: dict) -> str | None:
    """Render a chart spec to base64 PNG for types/layouts Recharts cannot handle."""
    chart_type = spec.get("type")
    title = spec.get("title", "Chart")
    x_label = spec.get("x_label", "")
    y_label = spec.get("y_label", "")
    data = spec.get("data") or []
    series = spec.get("series") or []

    if not data and not series:
        return None

    plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial", "sans-serif"]
    fig, ax = plt.subplots(figsize=(8.6, 4.8), dpi=180)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")

    try:
        if chart_type == "scatter":
            xs = [float(row.get("x", 0)) for row in data]
            ys = [float(row.get("y", 0)) for row in data]
            labels = [str(row.get("label", "")) for row in data]
            ax.scatter(xs, ys, color=PALETTE[0], s=75, zorder=3)
            for x, y, lbl in zip(xs, ys, labels):
                if lbl:
                    ax.annotate(lbl, (x, y), textcoords="offset points", xytext=(6, 4), fontsize=8.5)
            ax.grid(True, linestyle="--", alpha=0.4)
        elif chart_type in {"grouped_bar", "stacked_bar"} and series:
            labels = [str(row.get("label", "")) for row in data]
            x_idx = list(range(len(labels)))
            width = 0.8 / max(len(series), 1)
            bottoms = [0.0] * len(labels)
            for i, s in enumerate(series):
                vals = [float(v) for v in s.get("values", [])]
                name = str(s.get("name", f"Series {i + 1}"))
                color = PALETTE[i % len(PALETTE)]
                if chart_type == "stacked_bar":
                    ax.bar(x_idx, vals, bottom=bottoms, label=name, color=color)
                    bottoms = [b + v for b, v in zip(bottoms, vals)]
                else:
                    offset = (i - (len(series) - 1) / 2) * width
                    ax.bar([p + offset for p in x_idx], vals, width=width, label=name, color=color)
            ax.set_xticks(x_idx)
            ax.set_xticklabels(labels, rotation=20, ha="right", fontsize=9)
            ax.legend(frameon=False, fontsize=8.5)
            ax.grid(axis="y", linestyle="--", alpha=0.4)
        elif chart_type in {"pie", "doughnut"}:
            labels = [str(row.get("label", "")) for row in data]
            vals = [float(row.get("value", 0)) for row in data]
            wedgeprops = {"width": 0.45} if chart_type == "doughnut" else None
            ax.pie(vals, labels=labels, autopct="%1.1f%%", colors=PALETTE, wedgeprops=wedgeprops)
            ax.axis("equal")
        else:
            labels = [str(row.get("label", "")) for row in data]
            vals = [float(row.get("value", 0)) for row in data]
            ax.plot(labels, vals, marker="o", linewidth=2, color=PALETTE[0])
            ax.grid(axis="y", linestyle="--", alpha=0.4)

        ax.set_title(title, loc="left", fontsize=12, fontweight="bold", pad=12)
        if chart_type not in {"pie", "doughnut"}:
            if x_label:
                ax.set_xlabel(x_label, fontsize=9.5)
            if y_label:
                ax.set_ylabel(y_label, fontsize=9.5)
            ax.spines["top"].set_visible(False)
            ax.spines["right"].set_visible(False)

        buf = io.BytesIO()
        plt.tight_layout()
        plt.savefig(buf, format="png", dpi=180, bbox_inches="tight")
        buf.seek(0)
        return base64.b64encode(buf.getvalue()).decode("ascii")
    finally:
        plt.close(fig)
