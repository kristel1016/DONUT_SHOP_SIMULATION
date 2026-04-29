import matplotlib

# Use non-GUI backend for Flask/web apps
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import io
import base64
import numpy as np


def create_graph(df):
    if df.empty or "Donuts Produced" not in df.columns:
        return None

    x = np.arange(len(df["Donuts Produced"]))
    y = df["Donuts Produced"]

    fig, ax = plt.subplots(figsize=(11, 5.5))

    ax.plot(
        x,
        y,
        color="#AE2917",
        linewidth=3,
        marker="o",
        markersize=6,
        markerfacecolor="#F7F6EE",
        markeredgecolor="#AE2917",
        markeredgewidth=2
    )

    ax.fill_between(
        x,
        y,
        color="#FDC4B3",
        alpha=0.45
    )

    if len(y) > 2:
        z = np.polyfit(x, y, 2)
        p = np.poly1d(z)
        ax.plot(
            x,
            p(x),
            linestyle="--",
            linewidth=2,
            color="#6A3D1D"
        )

    ax.set_title(
        "Donut Throughput per Simulation Replication",
        fontsize=15,
        fontweight="bold",
        color="#6A3D1D"
    )

    ax.set_xlabel("Simulation Run", fontsize=11, color="#6A3D1D")
    ax.set_ylabel("Donuts Produced", fontsize=11, color="#6A3D1D")

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#FDC4B3")
    ax.spines["bottom"].set_color("#FDC4B3")

    ax.grid(True, linestyle="--", linewidth=0.5, alpha=0.3)

    fig.patch.set_facecolor("#F7F6EE")
    ax.set_facecolor("#fffaf6")
    ax.tick_params(colors="#6A3D1D")

    plt.tight_layout()

    img = io.BytesIO()

    fig.savefig(
        img,
        format="png",
        dpi=120,
        bbox_inches="tight",
        pad_inches=0.15
    )

    plt.close(fig)

    img.seek(0)

    return base64.b64encode(img.getvalue()).decode()