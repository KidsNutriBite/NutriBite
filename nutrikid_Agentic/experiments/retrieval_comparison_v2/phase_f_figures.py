"""Render the two publication figures from verified Phase F aggregate CSVs."""
import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator, FormatStrFormatter
import numpy as np

from artifacts import read, require

METHODS = ["dense", "bm25", "hybrid", "hybrid_rerank"]
LABELS = ["Dense", "BM25", "Hybrid", "Hybrid + reranking"]
METRICS = ["Recall@5", "Recall@10", "MRR@5", "MRR@10", "MAP@5"]
COLORS = ["#597895", "#e2a545", "#188675", "#744679"]
MARKERS = ["o", "s", "^", "D"]
CATEGORIES = {
    "General Nutrition & Nutrients": "General nutrition & nutrients",
    "Age-Specific Feeding": "Age-specific feeding",
    "Allergies & Intolerances": "Allergies & intolerances",
    "Pediatric Conditions": "Pediatric conditions",
    "Food Safety & Suitability": "Food safety & suitability",
    "Growth, Development & Reference Data": "Growth & reference data",
}


def rows(path):
    with path.open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def save(fig, dest, stem):
    fig.savefig(dest / (stem + ".pdf"), metadata={"Creator": "Matplotlib"})
    fig.savefig(dest / (stem + ".png"), dpi=450)
    plt.close(fig)


def plot(folder):
    require(read(folder/"run_config.json")["mode"] == "full", "Use full-run exports only")
    table = {r["method"]: r for r in rows(folder/"comparison.csv")}
    require(set(table)==set(METHODS) and all(int(r["paired_denominator"])>0 for r in table.values()),
            "Four methods with paired observations required")
    dest = folder/"analysis"
    dest.mkdir(exist_ok=True)
    plt.rcParams.update({"font.family":"DejaVu Sans", "font.size":8.5, "pdf.fonttype":42,
                         "axes.spines.top":False, "axes.spines.right":False, "axes.axisbelow":True,
                         "axes.linewidth":0.65, "grid.linewidth":0.5, "grid.color":"#d7dadd",
                         "legend.frameon":False, "figure.facecolor":"white"})
    fig, ax = plt.subplots(figsize=(7.16,3.40))
    fig.subplots_adjust(left=.092,right=.992,bottom=.12,top=.84)
    x=np.arange(len(METRICS))
    for n,(method,label,color,hatch) in enumerate(zip(METHODS,LABELS,COLORS,["","///","..","\\\\"])):
        ax.bar(x+(n-1.5)*.19,[float(table[method][k]) for k in METRICS],
               .18,label=label,color=color,hatch=hatch,edgecolor="#2c3439",linewidth=.55)
    ax.set_xticks(x,METRICS)
    ax.set_ylim(0,1.01)
    ax.set_ylabel("Macro-average score")
    ax.yaxis.set_major_locator(MultipleLocator(.2))
    ax.yaxis.set_major_formatter(FormatStrFormatter("%.1f"))
    ax.grid(axis="y")
    ax.legend(ncol=4,loc="lower center",bbox_to_anchor=(.5,1.01),columnspacing=1.8)
    save(fig,dest,"comparative_retrieval_metrics")

    bycat={(r["category"],r["method"]):r for r in rows(folder/"category_metrics.csv")}
    categories=list(CATEGORIES)
    fig,axes=plt.subplots(1,2,figsize=(7.16,3.85),sharey=True)
    fig.subplots_adjust(left=.32,right=.976,bottom=.14,top=.79,wspace=.16)
    y=np.arange(len(categories))
    for ax,metric in zip(axes,["Recall@10","MAP@5"]):
        for n,(method,label,color,marker) in enumerate(zip(METHODS,LABELS,COLORS,MARKERS)):
            values=[bycat[c,method][metric] for c in categories]
            ax.scatter([float(v) if v else np.nan for v in values], y+(n-1.5)*.155,
                       s=23,c=color,marker=marker,label=label,edgecolors="#26343a",linewidths=.4,zorder=3)
        for pos in y[:-1]:
            ax.axhline(pos+.5,color="#e7e9eb",linewidth=.65)
        ax.set_xlim(-.02,1.02)
        ax.set_xticks([0,.25,.5,.75,1],["0",".25",".50",".75","1"])
        ax.set_title(metric,fontsize=9.5)
        ax.grid(axis="x")
    axes[0].set_yticks(y,[CATEGORIES[c]+f"  (n={bycat[c,'dense']['paired_denominator']})" for c in categories],
                       fontsize=8)
    axes[0].set_ylim(len(y)-.5,-.5)
    fig.legend(*axes[0].get_legend_handles_labels(),loc="upper center",ncol=4,columnspacing=1.35)
    fig.text(.65,.028,"Category macro-average",ha="center",fontsize=8.5)
    save(fig,dest,"category_retrieval_comparison")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,default=Path(__file__).resolve().parent/"runs"/"phase_f")
    plot(p.parse_args().output)

