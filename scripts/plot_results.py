"""Render numerical RP100 threshold scenarios with the primary indicator withheld."""
from __future__ import annotations

import json
import os
from pathlib import Path
from tempfile import gettempdir

os.environ.setdefault("MPLCONFIGDIR", str(Path(gettempdir()) / "drought-matplotlib"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import numpy as np
import pyarrow.parquet as pq
import rasterio
from rasterio.features import geometry_mask
import shapely
from shapely.geometry import shape

from exposure import ROOT


def plot():
    result = json.loads((ROOT / "results/singapore_results.json").read_text())
    assignments = pq.read_table(ROOT / "data/derived/sgp_assignments.parquet")
    values = assignments["modelled_drought_months"].to_numpy()
    values = values[np.isfinite(values) & (values >= 0)]
    boundary = shapely.union_all([shape(f["geometry"]) for f in
        json.loads((ROOT / "data/raw/sgp_boundary.geojson").read_text())["features"]])
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11,
                         "axes.spines.top": False, "axes.spines.right": False})
    fig, (left, right) = plt.subplots(1, 2, figsize=(14, 6.7), gridspec_kw={"width_ratios": [1.2, 1]})
    fig.patch.set_facecolor("#f8fafc")
    with rasterio.open(ROOT / "data/raw/drought_sgp_window.tif") as dataset:
        data = dataset.read(1, masked=True)
        mask = geometry_mask([shapely.geometry.mapping(boundary)], data.shape, dataset.transform, invert=True)
        displayed = np.ma.masked_where(~mask, data)
        image = left.imshow(displayed, origin="upper", interpolation="nearest", cmap="YlOrBr",
                            extent=[dataset.bounds.left, dataset.bounds.right,
                                    dataset.bounds.bottom, dataset.bounds.top])
    for polygon in shapely.get_parts(boundary):
        x, y = polygon.exterior.xy
        left.plot(x, y, color="#334155", lw=.55)
    left.set(xlabel="Longitude", ylabel="Latitude", title="RP100 modelled drought months on selected land")
    left.set_aspect("equal")
    fig.colorbar(image, ax=left, shrink=.7, pad=.025, label="Months (publisher-described quantity)")
    sorted_values = np.sort(values)
    cutoffs = np.linspace(0, 6, 1201)
    shares = 100 * (len(values) - np.searchsorted(sorted_values, cutoffs, side="left")) / len(values)
    right.plot(cutoffs, shares, color="#a34b13", lw=2.5)
    selected = result["selected_threshold_scenario"]["minimum_modelled_months"]
    right.axvline(selected, color="#334155", ls="--", lw=1.3)
    right.text(.03, .83, f"Scenario: >={selected:g} month", transform=right.transAxes, color="#334155",
               bbox={"facecolor": "white", "edgecolor": "none", "alpha": .9, "pad": 2})
    marked_cutoffs = np.array([1, 2, 3, 6])
    marked_shares = 100 * (len(values) - np.searchsorted(sorted_values, marked_cutoffs, side="left")) / len(values)
    right.scatter(marked_cutoffs, marked_shares, color="#a34b13", zorder=4)
    right.set(xlim=(0, 6.2), ylim=(-4, 108), xlabel="Minimum modelled drought months",
              ylabel="Share of classified mapped records matching cutoff",
              title="Numerical threshold matches by scenario")
    right.yaxis.set_major_formatter(PercentFormatter())
    right.grid(axis="y", color="#cbd5e1", alpha=.7)
    scenario = result["selected_threshold_scenario"]
    right.text(.98, .62, f">={selected:g}-month scenario\n{scenario['matched_buildings']:,} matches ({scenario['matched_percent_classified']:.1f}%)\n"
               f"Primary indicator withheld\n{scenario['unknown_buildings']:,} unknown", transform=right.transAxes,
               ha="right", va="top", fontsize=11, bbox={"facecolor": "white", "edgecolor": "#e2e8f0", "pad": 9})
    fig.suptitle("Singapore | RP100 drought threshold-scenario diagnostics", fontsize=20, fontweight="bold", y=.97)
    fig.text(.5, .89, "Overture 2026-10-21.0 | selected 2016 land boundary | six-month SPEI <= -1.5 upstream", ha="center", color="#475569")
    fig.text(.06, .09, "One month is an unvalidated scenario cutoff. Monthly input support does not establish a primary exposure threshold.", fontsize=11)
    fig.text(.06, .055, "0.5-degree inputs -> 0.0083-degree bilinear grid. The publisher discourages local/regional applications.", fontsize=10, color="#475569")
    fig.text(.06, .025, "Exploratory co-location result; building damage, water-service disruption and physical building completeness are unestablished.", fontsize=10, color="#475569")
    fig.subplots_adjust(left=.065, right=.97, bottom=.22, top=.81, wspace=.32)
    fig.savefig(ROOT / "results/singapore_exposure.png", dpi=180, facecolor=fig.get_facecolor())
    plt.close(fig)


if __name__ == "__main__":
    plot()
