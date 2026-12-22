"""Score recorded predictions and plot peak shifts. No ESP32 or raw samples needed."""
import csv
from pathlib import Path
from statistics import mean

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
STATES = ["OFF", "LOW", "MEDIUM", "HIGH"]
PHASES = ["Original", "Validation"]
METHODS = ["RMS_only", "Axes_FFT", "Peak_only"]


def peaks(rows, phase, state):
    return [float(row["peak_hz"]) for row in rows
            if row["dataset"] == phase and row["setting"] == state]


def main():
    with (ROOT / "Data" / "trial_summary.csv").open(newline="", encoding="utf-8-sig") as src:
        rows = list(csv.DictReader(src))
    keys = {(r["dataset"], r["setting"], int(r["round"])) for r in rows}
    expected = {(p, s, i) for p in PHASES for s in STATES for i in (1, 2, 3)}
    if keys != expected or len(rows) != len(expected):
        raise ValueError("Expected exactly three trials per setting in each dataset.")

    for phase in PHASES:
        subset = [row for row in rows if row["dataset"] == phase]
        print(phase)
        for method in METHODS:
            hits = sum(row[method] == row["setting"] for row in subset)
            print(f"  {method:10} {hits:2d}/{len(subset)} ({hits/len(subset):.1%})")

    navy, teal = "#14365A", "#007E70"
    fig, ax = plt.subplots(figsize=(10.6, 4.4))
    fig.subplots_adjust(left=.125, right=.81, top=.76, bottom=.17)
    fig.text(.027, .899, "Where the strongest vibration peak fell", fontsize=17, weight="bold", color=navy)
    fig.text(.027, .818, "Each mark is the mean of three trials. Lines span the lowest to highest measured frequency.",
             fontsize=10.5, color="#455969")
    for i, state in enumerate(STATES):
        for j, phase in enumerate(PHASES):
            freq = peaks(rows, phase, state)
            y = 3-i + (0.135 if j == 0 else -0.135)
            color = [navy, teal][j]
            ax.plot([min(freq), max(freq)], [y, y], color=color, lw=3, solid_capstyle="round")
            ax.plot(mean(freq), y, marker=["o", "D"][j], color=color, ms=7)
            ax.text(42+5.35*j, 3-i, f"{mean(freq):.2f}", ha="center", va="center", fontsize=11,
                    clip_on=False, color=color, weight="bold")
    for x, phase, color in zip([42,47.35], PHASES, [navy,teal]):
        ax.text(x,3.51,phase,ha="center",color=color,weight="bold",fontsize=9,clip_on=False)
    ax.set(yticks=[3,2,1,0], yticklabels=STATES, xticks=range(0,41,5), ylim=(-.53,3.53), xlim=(0,40))
    ax.set_xlabel("Dominant frequency (Hz)", fontsize=10.5, labelpad=9, color=navy)
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0,pad=8,colors=navy)
    ax.set_axisbelow(True)
    ax.grid(axis="x",color="#DCE6EE")
    for y in [.5,1.5,2.5]:
        ax.axhline(y,color="#EAEFF4",lw=.8)
    fig.savefig(ROOT / "Images" / "peak_comparison.png",dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    main()
