"""Run with py compare_fan.py from Project_2_Vibration/Python Code.
Requires NumPy, pandas and Matplotlib. Reads recordings only, never edits them.
"""
from datetime import datetime
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

DATA = Path(__file__).resolve().parent.parent / "Data"
COLUMNS = ["time_ms", "ax_g", "ay_g", "az_g"]
COLORS = ["#1273A8", "#C76715", "#00836F"]
SPEEDS = ["off", "low", "medium", "high"]


def read_run(path):
    df = pd.read_csv(path, encoding="utf-8-sig")
    df.columns = df.columns.str.strip()
    if not set(COLUMNS).issubset(df.columns):
        raise ValueError("Expected columns " + ", ".join(COLUMNS))
    values = df[COLUMNS].to_numpy(dtype=float)
    if len(values) < 4 or not np.isfinite(values).all():
        raise ValueError("Missing or non-finite measurements, or too few samples")
    t = values[:, 0]
    dt = np.diff(t)
    # Timing check for this logger, normally 11 ms between rows.
    # Flag any step over 1 ms from the median, or any non-increasing time.
    median = np.median(dt)
    bad = np.flatnonzero((dt <= 0) | (np.abs(dt - median) > 1.0))
    centered = values[:, 1:] - values[:, 1:].mean(axis=0)
    rms = np.sqrt(np.mean(centered ** 2, axis=0))
    # Same time window and samples for every axis.
    combined = np.linalg.norm(rms)
    row = dict(file=path.name, samples=len(t), span_s=(t[-1]-t[0])/1000,
               median_ms=median, min_ms=dt.min(), max_ms=dt.max(),
               flagged_steps=len(bad), x_rms_g=rms[0], y_rms_g=rms[1],
               z_rms_g=rms[2], combined_rms_g=combined)
    print(f"{path.name} | {len(t)} samples | {row['span_s']:.3f} s | "
          f"min/median/max {dt.min():g}/{median:g}/{dt.max():g} ms | "
          f"combined {combined:.5f} g")
    if bad.size:
        j = bad[0]
        print(f"  CHECK: {bad.size} unusual interval(s). First: {t[j]:g} to "
              f"{t[j+1]:g} ms. Excluded from FFT. Keep the original CSV.")
        row["status"] = "Check timing"
        return row, None
    fs = 1000 / dt.mean()
    row.update(status="Timing check passed", logged_hz=fs)
    # One-sided peak amplitude for a Hann-windowed, mean-centered signal.
    n = len(t)
    window = np.hanning(n)
    freq = np.fft.rfftfreq(n, d=1/fs)
    amp = np.abs(np.fft.rfft(centered * window[:, None], axis=0)) / window.sum()
    amp[1:] *= 2
    if n % 2 == 0:
        amp[-1] /= 2
    return row, (freq, amp)


def main():
    if not DATA.is_dir():
        raise SystemExit(f"Cannot find {DATA}. Put this script inside Python Code.")
    rows, spectra = [], []
    for speed in SPEEDS:
        # Accept the original, repeated .csv extension and named repeat tests.
        files = sorted(DATA.glob("fan_" + speed + "*.csv"))
        if not files:
            print(f"Missing fan_{speed}.csv in {DATA}")
        for path in files:
            try:
                row, spectrum = read_run(path)
            except (OSError, ValueError) as exc:
                print(f"Could not read {path.name}: {exc}")
                continue
            rows.append(row)
            if spectrum is not None:
                spectra.append((path.name.split('.')[0][4:].upper(), *spectrum))
    if not rows:
        raise SystemExit("No usable fan CSVs found.")
    out = DATA / datetime.now().strftime("comparison_%Y%m%d_%H%M%S_%f")
    out.mkdir()
    pd.DataFrame(rows).to_csv(out / "fan_summary.csv", index=False, float_format="%.7f")
    if spectra:
        fig, axes = plt.subplots(len(spectra), 1, sharex=True, sharey=True,
                                 figsize=(10, 2.2*len(spectra)+1.8), squeeze=False)
        for ax, (name, freq, amp) in zip(axes[:, 0], spectra):
            keep = (freq >= 0.5) & (freq <= 40)
            for i, label in enumerate("XYZ"):
                ax.plot(freq[keep], amp[keep, i]*1000, lw=1.1, label=label, color=COLORS[i])
            ax.set_title(name, loc="left", fontsize=11, weight="bold", color="#1D3650")
            ax.set_ylabel("Amplitude (mg)")
            ax.grid(alpha=.2)
            ax.spines[['top', 'right']].set_visible(False)
        axes[0, 0].legend(loc="upper right", ncol=3, frameon=False)
        axes[-1, 0].set(xlabel="Frequency (Hz)", xlim=(0.5, 40), ylim=(0, None))
        fig.suptitle("Fan vibration spectra", x=.09, ha="left", weight="bold", fontsize=16)
        fig.text(.09, .025, "Only runs passing the timing check appear here.   1 mg = 0.001 g.   Peaks may include aliasing.", fontsize=9)
        fig.tight_layout(rect=[0,.06,1,.975])
        fig.savefig(out / "fan_spectra.png", dpi=180)
        plt.close(fig)
    print(f"Results saved in {out}")


if __name__ == "__main__":
    main()
