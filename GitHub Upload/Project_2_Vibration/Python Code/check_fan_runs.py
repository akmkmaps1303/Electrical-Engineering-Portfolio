"""Check 10-second ADXL345 fan trials recorded at 11 ms per sample.

Save next to vibration_logger.py in Python Code. Run: py check_fan_runs.py
Uses NumPy, pandas and Matplotlib. No hardware connection required.
All output goes into a new Data/checked_* folder. Original CSVs stay intact.
"""
from datetime import datetime
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "Data"
COLUMNS = ["time_ms", "ax_g", "ay_g", "az_g"]
STEP_MS = 11  # Observed interval for this experiment
MIN_SECONDS = 9.5  # Keep at least 95% of the planned 10 seconds
COLORS = ["#1273A8", "#C76715", "#00836F"]


def check_run(path, out):
    df = pd.read_csv(path, encoding="utf-8-sig")
    df.columns = df.columns.str.strip()
    if not set(COLUMNS).issubset(df.columns):
        raise ValueError("Expected columns " + ", ".join(COLUMNS))
    data = df[COLUMNS].to_numpy(dtype=float)
    if len(data) < 2 or not np.isfinite(data).all():
        raise ValueError("Too few records or invalid measurements")

    # Split where the interval changes. Never connect samples across a gap.
    t = data[:, 0]
    cuts = np.flatnonzero(np.diff(t) != STEP_MS) + 1
    edges = np.r_[0, cuts, len(t)]
    k = int(np.argmax(np.diff(edges)))
    start, stop = edges[k:k+2]
    seconds = (t[stop-1] - t[start]) / 1000
    row = dict(file=path.name, total_samples=len(t), irregular_steps=len(cuts),
               longest_block_s=seconds, before_block=start, after_block=len(t)-stop)
    if len(cuts):
        j = cuts[0]
        row.update(first_jump_from_ms=t[j-1], first_jump_to_ms=t[j])
        print(f"  First irregular step: {t[j-1]:g} to {t[j]:g} ms")
    if seconds < MIN_SECONDS:
        row["status"] = "REVIEW"
        print(f"  REVIEW | longest 11 ms block is {seconds:.3f} s. Check or repeat this run.")
        return row, None

    # Use the same continuous portion for both RMS and the spectrum.
    block = df.iloc[start:stop]
    block.to_csv(out / path.name, index=False)
    xyz = data[start:stop, 1:]
    centered = xyz - xyz.mean(axis=0)
    rms = np.sqrt(np.mean(centered**2, axis=0))
    combined = np.linalg.norm(rms)
    n = len(block)
    window = np.hanning(n)
    freq = np.fft.rfftfreq(n, d=STEP_MS / 1000)
    amp = np.abs(np.fft.rfft(centered * window[:, None], axis=0)) / window.sum()
    amp[1:(n+1)//2] *= 2  # One-sided amplitudes except DC and any Nyquist bin
    band = (freq >= 0.5) & (freq <= 40)
    freq, mg = freq[band], amp[band] * 1000
    i, axis = np.unravel_index(mg.argmax(), mg.shape)
    status = "TRIMMED" if len(cuts) else "OK"
    row.update(status=status, used_samples=n, logged_hz=1000/STEP_MS,
               start_ms=t[start], end_ms=t[stop-1], x_rms_g=rms[0],
               y_rms_g=rms[1], z_rms_g=rms[2], combined_rms_g=combined,
               peak_axis="XYZ"[axis], peak_hz=freq[i], peak_mg=mg[i, axis])
    print(f"  {status} | kept {n}/{len(t)} samples ({seconds:.3f} s) | "
          f"combined RMS {combined:.5f} g | largest bin {freq[i]:.2f} Hz on {'XYZ'[axis]}")
    return row, (row, freq, mg)


def save_chart(spectra, out):
    fig, axes = plt.subplots(len(spectra), 1, sharex=True, sharey=True,
                             figsize=(10, 2.2*len(spectra)+1.5), squeeze=False)
    for ax, (row, freq, mg) in zip(axes[:, 0], spectra):
        for i, label in enumerate("XYZ"):
            ax.plot(freq, mg[:, i], lw=1.1, label=label, color=COLORS[i])
        name = row["file"][4:].split(".csv")[0].replace("_", " ").upper()
        if row["status"] == "TRIMMED":
            name += "  (trimmed)"
        ax.set_title(name, loc="left", fontsize=11, weight="bold", color="#1D3650")
        ax.set_title(f"Largest bin   {row['peak_hz']:.2f} Hz   /   {row['peak_axis']}   /   "
                     f"{row['peak_mg']:.2f} mg", loc="right", fontsize=10)
        ax.set_ylabel("Amplitude (mg)")
        ax.grid(alpha=.2)
        ax.spines[["top", "right"]].set_visible(False)
    axes[-1, 0].set(xlabel="Frequency (Hz)", xlim=(0.5, 40), ylim=(0, None))
    fig.suptitle("Fan vibration spectra", x=.09, y=.985, ha="left", weight="bold", fontsize=16)
    fig.legend(*axes[0, 0].get_legend_handles_labels(), loc="upper right",
               bbox_to_anchor=(.98,.985), ncol=3, frameon=False)
    fig.text(.09, .018, "Each panel uses one continuous block of at least 9.5 s.     "
             "1 mg = 0.001 g.     Peaks may include aliasing.", fontsize=9)
    fig.tight_layout(rect=[0,.045,1,.96])
    fig.savefig(out / "fan_spectra.png", dpi=170)
    plt.close(fig)


def main():
    paths = [p for speed in ("off", "low", "medium", "high")
             for p in sorted(DATA.glob("fan_" + speed + "*.csv")) if p.is_file()]
    if not paths:
        raise SystemExit(f"No fan CSVs found in {DATA}. Put the script in Python Code.")
    out = DATA / datetime.now().strftime("checked_%Y%m%d_%H%M%S_%f")
    out.mkdir()
    rows, spectra = [], []
    for path in paths:
        print(path.name)
        try:
            row, result = check_run(path, out)
        except (OSError, ValueError) as exc:
            print(f"  REVIEW | {exc}")
            row, result = dict(file=path.name, status="REVIEW", reason=str(exc)), None
        rows.append(row)
        if result is not None:
            spectra.append(result)
    pd.DataFrame(rows).to_csv(out / "fan_summary.csv", index=False, float_format="%.7f")
    if spectra:
        save_chart(spectra, out)
    print(f"Results saved in {out}")


if __name__ == "__main__":
    main()
