# -*- coding: utf-8 -*-
"""Shared plotting style: Nature Communications submission specification."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# 180 mm double column, 88 mm single column
MM = 1 / 25.4
W2 = 180 * MM
W1 = 88 * MM

# Okabe-Ito colour-blind safe palette
BLUE = "#0072B2"
SKY = "#56B4E9"
ORANGE = "#E69F00"
VERMILLION = "#D55E00"
GREEN = "#009E73"
GREY = "#9E9E9E"
LGREY = "#D9D9D9"
BLACK = "#1A1A1A"

# trajectory classes (K = 4 free-pi LCGA; consistent in every figure)
C1 = BLUE       # moderate-decreasing (reference class)
C2 = "#93A9B8"  # very-low stable-decreasing (blue-grey)
C3 = ORANGE     # high-rising
C4 = VERMILLION  # high-steep rising (primary contrast class)
CLS = [C1, C2, C3, C4]
CLS_LAB = ["Moderate-decreasing", "Very-low decreasing", "High-rising", "High-steep rising"]
CLS_TEXT = [C1, "#5E7486", "#B36B00", "#A84800"]

# environmental quality strata
ENV = {"Poor": "#A6611A", "Middle": "#DFC27D", "Good": "#018571"}
ENV_ORDER = ["Poor", "Middle", "Good"]


def setup():
    plt.rcParams.update({
        "font.family": "Arial",
        "font.size": 6.5,
        "axes.labelsize": 6.5,
        "axes.titlesize": 7,
        "xtick.labelsize": 6,
        "ytick.labelsize": 6,
        "legend.fontsize": 6,
        "axes.linewidth": 0.6,
        "xtick.major.width": 0.6,
        "ytick.major.width": 0.6,
        "xtick.major.size": 2.5,
        "ytick.major.size": 2.5,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "savefig.dpi": 400,
    })


def panel(ax, letter, dx=-0.02, dy=1.02):
    ax.text(dx, dy, letter, transform=ax.transAxes, fontsize=8, fontweight="bold",
            va="bottom", ha="left")


def save(fig, name):
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(here, "figures")
    os.makedirs(out, exist_ok=True)
    fig.savefig(os.path.join(out, name + ".pdf"), bbox_inches="tight", pad_inches=0.02)
    png = os.path.join(out, name + ".png")
    fig.savefig(png, dpi=600, bbox_inches="tight", pad_inches=0.02, facecolor="white")
    # submission requirement: opaque white background, RGB (no alpha channel)
    from PIL import Image
    Image.open(png).convert("RGB").save(png, dpi=(600, 600))
    plt.close(fig)
    return os.path.join(out, name + ".pdf"), png
