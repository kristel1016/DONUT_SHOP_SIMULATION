import io
import base64

import matplotlib

# Use non-GUI backend for Flask/web applications
matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator


def create_graph(df):

    # Return nothing if dataframe has no data
    if df.empty:
        return None

    # Required columns for the bar graph
    required_columns = [
        "Production Orders",
        "Accepted Orders",
        "Completed Batches",
        "Unfinished Orders",
        "Lost Orders"
    ]

    # Check if all required columns exist in the dataframe
    for column in required_columns:
        if column not in df.columns:
            return None

    # Compute average values from all simulation replications
    averages = df[required_columns].mean()

    # Labels displayed in the graph
    categories = [
        "Production\nOrders",
        "Accepted\nOrders",
        "Completed\nBatches",
        "Unfinished\nOrders",
        "Lost\nOrders"
    ]

    # Rounded average values for each category
    values = [
        round(averages["Production Orders"]),
        round(averages["Accepted Orders"]),
        round(averages["Completed Batches"]),
        round(averages["Unfinished Orders"]),
        round(averages["Lost Orders"])
    ]

    # Custom color palette used in the system
    colors = [
        "#6A3D1D",  # Chocolate
        "#AE2917",  # Cherry
        "#C96B55",  # Soft brown red
        "#FDC4B3",  # Peony
        "#8B1E12"   # Dark cherry
    ]

    # Create graph figure
    fig, ax = plt.subplots(figsize=(12, 5.8))

    # Create bar graph
    bars = ax.bar(
        categories,
        values,
        color=colors,
        edgecolor="#6A3D1D",
        linewidth=1.4,
        width=0.62
    )

    # Add value labels above each bar
    for bar in bars:
        height = bar.get_height()

        ax.text(
            bar.get_x() + bar.get_width() / 2,
            height + 0.5,
            f"{int(height)}",
            ha="center",
            va="bottom",
            fontsize=13,
            fontweight="bold",
            color="#6A3D1D"
        )

    # Graph title and labels
    ax.set_title(
        "Average Production Order Status",
        fontsize=18,
        fontweight="bold",
        color="#6A3D1D",
        pad=16
    )

    ax.set_xlabel(
        "Production Order Categories",
        fontsize=13,
        fontweight="bold",
        color="#6A3D1D",
        labelpad=10
    )

    ax.set_ylabel(
        "Average Count Across 30 Replications",
        fontsize=13,
        fontweight="bold",
        color="#6A3D1D",
        labelpad=10
    )

    # Display whole numbers only on the Y-axis
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))

    # Add extra space above the tallest bar
    max_value = max(values) if values else 1
    ax.set_ylim(0, max_value * 1.20)

    # Clean graph border style
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#FDC4B3")
    ax.spines["bottom"].set_color("#FDC4B3")

    # Add horizontal grid lines
    ax.grid(
        True,
        axis="y",
        linestyle="--",
        linewidth=0.6,
        alpha=0.35
    )

    # Customize tick labels
    ax.tick_params(axis="x", labelsize=11, colors="#6A3D1D")
    ax.tick_params(axis="y", labelsize=11, colors="#6A3D1D")

    # Explanation shown inside the graph
    explanation = (
        "This bar graph compares the average number of\n"
        "production orders, accepted orders, completed batches,\n"
        "unfinished orders, and lost orders."
    )

    ax.text(
        0.98,
        0.95,
        explanation,
        transform=ax.transAxes,
        ha="right",
        va="top",
        fontsize=10,
        color="#6A3D1D",
        bbox=dict(
            boxstyle="round,pad=0.45",
            facecolor="#F7F6EE",
            edgecolor="#FDC4B3",
            linewidth=1.2
        )
    )

    # Set graph background colors
    fig.patch.set_facecolor("#F7F6EE")
    ax.set_facecolor("#fffaf6")

    plt.tight_layout()

    # Convert graph into base64 image for HTML display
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