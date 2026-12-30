"""
Architecture diagram matching the draw.io card-flow style:
title + subtitle, horizontal boxes with icon + bold label + subtitle,
thick colored borders, arrows between boxes.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, Circle, FancyArrowPatch, Arc, Wedge
from matplotlib.path import Path
import matplotlib.patheffects as pe
import numpy as np
import os

os.makedirs("docs", exist_ok=True)

FIG_W, FIG_H = 20, 9
fig, ax = plt.subplots(figsize=(FIG_W, FIG_H))
ax.set_xlim(0, FIG_W)
ax.set_ylim(0, FIG_H)
ax.axis("off")
fig.patch.set_facecolor("#F5F6FA")

# ── helpers ───────────────────────────────────────────────────────────────────
def rr(x, y, w, h, r=0.22, fill="#fff", border="#ccc", lw=2.5, z=2, alpha=1.0):
    ax.add_patch(FancyBboxPatch((x, y), w, h,
        boxstyle=f"round,pad=0,rounding_size={r}",
        linewidth=lw, edgecolor=border, facecolor=fill, alpha=alpha, zorder=z))

def circle(cx, cy, r, fill, border=None, lw=1.5, z=4):
    ax.add_patch(Circle((cx, cy), r, facecolor=fill,
                         edgecolor=border or fill, linewidth=lw, zorder=z))

def line(x1, y1, x2, y2, color="#444", lw=2, z=4):
    ax.plot([x1, x2], [y1, y2], color=color, linewidth=lw, zorder=z,
            solid_capstyle="round")

def txt(x, y, s, size=11, color="#1a1f4e", weight="normal",
        ha="center", va="center", z=5, alpha=1.0, style="normal"):
    ax.text(x, y, s, ha=ha, va=va, fontsize=size, color=color,
            fontweight=weight, zorder=z, alpha=alpha, style=style,
            multialignment="center")

# ── ICONS (drawn with patches) ────────────────────────────────────────────────

def icon_python(cx, cy, s=0.38):
    """Python interlocking snake-body logo approximation."""
    # Blue body (top-left D)
    ax.add_patch(mpatches.FancyBboxPatch(
        (cx - s*0.95, cy + s*0.05), s*0.9, s*0.85,
        boxstyle="round,pad=0,rounding_size=0.14",
        facecolor="#306998", edgecolor="none", zorder=5))
    # Yellow body (bottom-right D)
    ax.add_patch(mpatches.FancyBboxPatch(
        (cx + s*0.05, cy - s*0.90), s*0.9, s*0.85,
        boxstyle="round,pad=0,rounding_size=0.14",
        facecolor="#FFD43B", edgecolor="none", zorder=5))
    # White circles for snake eyes / belly
    circle(cx - s*0.28, cy + s*0.72, s*0.13, "white", z=6)
    circle(cx + s*0.28, cy - s*0.72, s*0.13, "#306998", z=6)
    # Connecting bumps
    ax.add_patch(mpatches.FancyBboxPatch(
        (cx - s*0.18, cy - s*0.10), s*0.36, s*0.20,
        boxstyle="round,pad=0,rounding_size=0.08",
        facecolor="#306998", edgecolor="none", zorder=6))
    ax.add_patch(mpatches.FancyBboxPatch(
        (cx - s*0.18, cy - s*0.10), s*0.36, s*0.20,
        boxstyle="round,pad=0,rounding_size=0.08",
        facecolor="#FFD43B", edgecolor="none", alpha=0.5, zorder=6))

def icon_kafka(cx, cy, s=0.38):
    """Kafka node-network icon: central circle + 3 outer nodes + lines."""
    node_color = "#231F20"
    edge_color = "#E87722"
    # Lines first
    offsets = [(0, s*0.72), (s*0.65, -s*0.38), (-s*0.65, -s*0.38)]
    for ox, oy in offsets:
        line(cx, cy, cx+ox, cy+oy, color=edge_color, lw=2.5, z=4)
    # Outer nodes
    for ox, oy in offsets:
        circle(cx+ox, cy+oy, s*0.18, edge_color, border="#fff", lw=1.5, z=5)
    # Center node
    circle(cx, cy, s*0.24, node_color, border="#fff", lw=2, z=5)
    # Center ring
    circle(cx, cy, s*0.14, "white", border="none", lw=0, z=6)

def icon_databricks(cx, cy, s=0.38, color="#FF3621"):
    """Databricks starburst / delta triangle."""
    # 3 stacked horizontal bars forming a triangle shape
    for i, (w, yoff) in enumerate([(s*1.1, 0), (s*0.75, s*0.42), (s*0.38, s*0.78)]):
        ax.add_patch(mpatches.FancyBboxPatch(
            (cx - w/2, cy - s*0.55 + yoff), w, s*0.32,
            boxstyle="round,pad=0,rounding_size=0.08",
            facecolor=color, edgecolor="none", zorder=5,
            alpha=1.0 - i*0.1))

def icon_dbt(cx, cy, s=0.38):
    """dbt logo: inverted triangle with circle."""
    # filled downward triangle
    tri = plt.Polygon([
        [cx,          cy - s*0.72],
        [cx - s*0.82, cy + s*0.48],
        [cx + s*0.82, cy + s*0.48],
    ], closed=True, facecolor="#FF694B", edgecolor="none", zorder=5)
    ax.add_patch(tri)
    # white circle inside
    circle(cx, cy - s*0.05, s*0.30, "white", z=6)
    # orange dot in center
    circle(cx, cy - s*0.05, s*0.14, "#FF694B", z=7)

def icon_dash(cx, cy, s=0.38):
    """Plotly Dash: simple bar-chart style in Dash blue/teal."""
    bars = [(0, 0.3), (0.32, 0.65), (0.64, 0.45), (0.96, 0.85)]
    bw = s * 0.26
    for i, (xo, h) in enumerate(bars):
        bx_ = cx - s*0.6 + xo*s*1.2
        by_ = cy - s*0.55
        ax.add_patch(mpatches.FancyBboxPatch(
            (bx_, by_), bw, s*1.1*h,
            boxstyle="round,pad=0,rounding_size=0.05",
            facecolor="#119DFF" if i % 2 == 0 else "#0D76BF",
            edgecolor="none", zorder=5))

def icon_consumer(cx, cy, s=0.38):
    """Consumer/storage: simple database cylinder style."""
    # Cylinder body
    ax.add_patch(mpatches.FancyBboxPatch(
        (cx - s*0.65, cy - s*0.55), s*1.3, s*0.95,
        boxstyle="round,pad=0,rounding_size=0.08",
        facecolor="#34A853", edgecolor="none", zorder=5))
    # Top ellipse
    ax.add_patch(mpatches.Ellipse(
        (cx, cy + s*0.40), s*1.3, s*0.38,
        facecolor="#4DB66A", edgecolor="none", zorder=6))
    # Lines on body
    for yoff in [0.15, -0.1]:
        line(cx - s*0.65, cy + yoff, cx + s*0.65, cy + yoff,
             color="white", lw=1.2, z=7)

# ── BOXES config ──────────────────────────────────────────────────────────────
BOXES = [
    dict(fill="#E3F2FD", border="#2196F3",
         title="Python\nProducers",    sub="(Orders · Payments · Clicks)",
         icon=icon_python),
    dict(fill="#EDE7F6", border="#7B1FA2",
         title="Apache\nKafka",         sub="(3 Topics · KRaft · Docker)",
         icon=icon_kafka),
    dict(fill="#FFF3E0", border="#E65100",
         title="Databricks\nBronze",    sub="(Raw Ingestion)",
         icon=lambda cx, cy: icon_databricks(cx, cy, color="#E65100")),
    dict(fill="#E8F5E9", border="#2E7D32",
         title="Databricks\nSilver",    sub="(Transform & Validate)",
         icon=lambda cx, cy: icon_databricks(cx, cy, color="#2E7D32")),
    dict(fill="#FFFDE7", border="#F9A825",
         title="dbt\nGold",             sub="(daily_revenue · top_products\n· customer_ltv)",
         icon=icon_dbt),
    dict(fill="#FCE4EC", border="#C62828",
         title="Plotly\nDash",          sub="(Analytics Dashboard\nlocalhost:8050)",
         icon=icon_dash),
]

N      = len(BOXES)
BOX_W  = 2.55
BOX_H  = 3.20
GAP    = 0.42
total  = N * BOX_W + (N-1) * GAP
START  = (FIG_W - total) / 2
BOX_Y  = 1.60   # bottom of boxes

centers = [START + i*(BOX_W + GAP) + BOX_W/2 for i in range(N)]

ICON_Y   = BOX_Y + BOX_H - 1.10   # icon center
TITLE_Y  = BOX_Y + 1.30
SUB_Y    = BOX_Y + 0.52

# ── Draw each box ─────────────────────────────────────────────────────────────
for i, (b, cx) in enumerate(zip(BOXES, centers)):
    bx = cx - BOX_W/2

    # Subtle shadow
    rr(bx+0.06, BOX_Y-0.06, BOX_W, BOX_H, r=0.22,
       fill="#00000012", border="none", lw=0, z=1)

    # Box
    rr(bx, BOX_Y, BOX_W, BOX_H, r=0.22,
       fill=b["fill"], border=b["border"], lw=3, z=2)

    # Icon
    b["icon"](cx, ICON_Y)

    # Title
    txt(cx, TITLE_Y, b["title"], size=14, weight="bold", color="#1a1f4e", z=5)

    # Subtitle
    txt(cx, SUB_Y, b["sub"], size=8.5, color="#666666", z=5)

# ── Arrows ────────────────────────────────────────────────────────────────────
ARROW_Y = BOX_Y + BOX_H / 2
for i in range(N-1):
    ax1 = centers[i] + BOX_W/2 + 0.03
    ax2 = centers[i+1] - BOX_W/2 - 0.03
    ay  = ARROW_Y
    ax.annotate("", xy=(ax2, ay), xytext=(ax1, ay),
                arrowprops=dict(arrowstyle="-|>",
                                color="#444444", lw=2.8,
                                mutation_scale=20),
                zorder=10)

# ── Title ─────────────────────────────────────────────────────────────────────
txt(FIG_W/2, FIG_H - 0.65,
    "E-Commerce Lakehouse",
    size=30, weight="bold", color="#1a1f4e")
txt(FIG_W/2, FIG_H - 1.30,
    "End-to-End Data Pipeline",
    size=15, color="#888888")

# ── Save ──────────────────────────────────────────────────────────────────────
plt.tight_layout(pad=0.2)
plt.savefig("docs/architecture.png", dpi=180, bbox_inches="tight",
            facecolor="#F5F6FA", edgecolor="none")
plt.close()
print("Saved docs/architecture.png")
