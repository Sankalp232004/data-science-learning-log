from __future__ import annotations

import matplotlib.pyplot as plt
import seaborn as sns


def apply_executive_theme() -> None:
    """Apply consistent consulting-grade typography and layout across portfolio charts."""
    sns.set_theme(style="whitegrid", context="notebook")
    plt.rcParams.update(
        {
            "figure.dpi": 140,
            "axes.titleweight": "bold",
            "axes.titlesize": 12.5,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "legend.frameon": True,
        }
    )
