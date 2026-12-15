"""Shared chart style. Every chart says on its face that the data is simulated."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from simulate_orders import ROOT

BLUE, ORANGE, GREY, INK, MUTED = "#2a78d6", "#eb6834", "#b5b5b5", "#191919", "#666666"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 11, "axes.edgecolor": "#cccccc", "axes.labelcolor": MUTED,
    "xtick.color": MUTED, "ytick.color": INK, "text.color": INK, "axes.spines.top": False,
    "axes.spines.right": False, "axes.titlesize": 11.5, "axes.titlelocation": "left",
})


def finish(fig, name, title, source="Simulated order history"):
    fig.suptitle(title, x=0.02, ha="left", fontsize=14, fontweight="bold")
    fig.text(0.02, 0.01, f"{source}. Lantern Eats is an invented company.", fontsize=9, color=MUTED)
    fig.tight_layout(rect=(0, 0.04, 1, 0.97))
    fig.savefig(ROOT / "docs" / "images" / f"{name}.png", dpi=130, metadata={"Software": None})
    plt.close(fig)
