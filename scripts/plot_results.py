"""Plot the publisher-described quantity without analyst exposure cutoffs."""
from __future__ import annotations

import json
import os
from pathlib import Path
from tempfile import gettempdir

os.environ.setdefault("MPLCONFIGDIR", str(Path(gettempdir()) / "drought-matplotlib"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pyarrow.parquet as pq

from exposure import ROOT


def plot():
    result = json.loads((ROOT / "results/singapore_results.json").read_text())
    assignments = pq.read_table(ROOT / "data/derived/sgp_assignments.parquet")
    values = assignments["modelled_drought_months"].to_numpy()
    values = values[np.isfinite(values) & (values >= 0)]
    summary = result["baseline_point_on_surface"]
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11,
                         "axes.spines.top": False, "axes.spines.right": False})
    fig, ax = plt.subplots(figsize=(11, 6.5))
    fig.patch.set_facecolor("#f8fafc")
    ax.hist(values, bins=30, color="#527b91", edgecolor="#f8fafc")
    ax.set(xlabel="Publisher-described modelled drought months (RP100)",
           ylabel="Mapped records with a valid sample",
           title="Distribution of sampled source values; histogram bins are display choices")
    ax.grid(axis="y", color="#cbd5e1", alpha=.5)
    ax.set_axisbelow(True)
    q = summary["source_value_quantiles_classified"]
    ax.text(.97, .94, f"{summary['classified_buildings']:,} valid samples / {summary['unknown_buildings']:,} unknown\n"
            f"Range: {q['min']:.3f} to {q['max']:.3f} months\nMedian: {q['median']:.3f} months",
            transform=ax.transAxes, ha="right", va="top",
            bbox={"facecolor": "white", "edgecolor": "#e2e8f0", "pad": 8})
    fig.suptitle("Singapore sampling audit | no local exposure indicator", fontsize=19, fontweight="bold", y=.97)
    fig.text(.5, .895, "Source condition: six-month SPEI <= -1.5 | 100-year return period | no added month cutoff", ha="center", color="#475569")
    fig.text(.08, .12, "Publisher discourages local/regional use. These samples are computational diagnostics, not a Singapore hazard assessment.", fontsize=10)
    fig.text(.08, .075, "0.5-degree input support -> 0.0083-degree bilinear delivery. Fine pixel differences do not establish building-scale hazard.", fontsize=10, color="#475569")
    fig.text(.08, .03, "Overture 2026-10-21.0; selected 2016 land boundary. Damage, service disruption and building impact probability are unmeasured.", fontsize=10, color="#475569")
    fig.subplots_adjust(left=.09, right=.96, bottom=.245, top=.79)
    fig.savefig(ROOT / "results/singapore_sampling_diagnostic.png", dpi=180, facecolor=fig.get_facecolor())
    plt.close(fig)


if __name__ == "__main__":
    plot()
