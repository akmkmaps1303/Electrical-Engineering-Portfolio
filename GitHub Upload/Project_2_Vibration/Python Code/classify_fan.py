"""Compare two fan classifiers on the 12 numbered trials from fan_trials.py.
Save in Python Code, then run: py classify_fan.py
Uses NumPy, pandas and Matplotlib. No connected hardware needed.
"""
from datetime import datetime
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "Data"
SETTINGS = ["OFF", "LOW", "MEDIUM", "HIGH"]
COLORS = ["#1267A3", "#CC6A14", "#00836F"]
AXES = ["x_g", "y_g", "z_g"]  # RMS features, after centering


def measure(path):
    """Extract one set of features from one whole recording."""
    data = pd.read_csv(path, encoding="utf-8-sig")
    data.columns = data.columns.str.strip()
    cols = ["time_ms", "ax_g", "ay_g", "az_g"]
    if not set(cols).issubset(data.columns):
        raise ValueError(f"{path.name} needs the columns {cols}")
    raw = data[cols].to_numpy(dtype=float)
    if len(raw) != 910 or not np.isfinite(raw).all() or not np.all(np.diff(raw[:, 0]) == 11):
        raise ValueError(f"{path.name} needs 910 valid samples spaced 11 ms apart. Check the recording.")
    xyz = raw[:, 1:]
    centered = xyz - xyz.mean(axis=0)
    rms = np.sqrt(np.mean(centered**2, axis=0))

    # Match the Hann-windowed, one-sided spectrum in check_fan_runs.py.
    w = np.hanning(len(xyz))
    freq = np.fft.rfftfreq(len(w), d=0.011)
    band = (freq >= 0.5) & (freq <= 40)  # excludes DC and Nyquist
    fft = np.fft.rfft(centered * w[:, None], axis=0)
    mg = 2000 * np.abs(fft[band]) / w.sum()
    freq = freq[band]
    idx, axis = np.unravel_index(mg.argmax(), mg.shape)
    features = dict(x_g=rms[0], y_g=rms[1], z_g=rms[2],
                    combined_g=np.linalg.norm(rms), peak_hz=freq[idx],
                    peak_axis="XYZ"[axis], peak_mg=mg[idx, axis])
    return features, (freq, mg)


def predict(table, features):
    """Hold out each round once. Fit every scale and class mean on the other two."""
    predictions = pd.Series(index=table.index, dtype=object)
    for held_out in [1, 2, 3]:
        test = table["trial"] == held_out
        train = table.loc[~test]
        # Putting Hz and g on comparable scales prevents Hz dominating by unit size.
        # Work on a writable copy because pandas can return a read-only view.
        scale = train[features].std(ddof=0).to_numpy(copy=True)
        scale[scale < 1e-12] = 1
        means = train.groupby("setting")[features].mean().loc[SETTINGS].to_numpy()
        for index in table.index[test]:
            point = table.loc[index, features].to_numpy(dtype=float)
            distances = np.linalg.norm((point - means) / scale, axis=1)
            winners = np.flatnonzero(np.isclose(distances, distances.min(), rtol=1e-10, atol=1e-12))
            predictions.at[index] = SETTINGS[winners[0]] if len(winners) == 1 else "TIE"
    return predictions


def chart(table, spectra, out):
    fig, grid = plt.subplots(4, 3, figsize=(13, 8.4), sharex=True, sharey=True)
    for ax, (_, row), (freq, mg) in zip(grid.flat, table.iterrows(), spectra):
        for j, axis in enumerate("XYZ"):
            ax.plot(freq, mg[:, j], color=COLORS[j], lw=1, label=axis)
        ax.set_title(f"{row.setting} {row.trial}", loc="left", weight="bold", color="#183855", fontsize=10)
        ax.set_title(f"{row.peak_axis}   {row.peak_hz:.2f} Hz", loc="right", fontsize=10)
        ax.grid(alpha=.18)
        ax.spines[["top", "right"]].set_visible(False)
    # Set the shared limits after plotting every panel so a quiet OFF trial
    # cannot clip the larger vibration peaks elsewhere in the grid.
    peak = max(float(amp.max()) for _, amp in spectra)
    grid[0, 0].set(xlim=(0.5, 40), ylim=(0, 1.08 * peak if peak > 0 else 1))
    for ax in grid[:, 0]:
        ax.set_ylabel("Amplitude (mg)")
    for ax in grid[-1]:
        ax.set_xlabel("Frequency (Hz)")
    fig.suptitle("Fan vibration by setting and trial", x=.058, ha="left", weight="bold", fontsize=17)
    fig.legend(*grid[0, 0].get_legend_handles_labels(), loc="upper right",
               bbox_to_anchor=(.98,.985), ncol=3, frameon=False)
    fig.text(.058, .018, "Top right shows the strongest measured peak in each panel. "
             "Peaks may include aliasing. All plots use the same amplitude scale.", fontsize=10)
    fig.tight_layout(rect=[0,.045,1,.955])
    fig.savefig(out / "trial_spectra.png", dpi=165)
    plt.close(fig)


def main():
    rows, spectra = [], []
    # Ignore pilot runs and prior analysis folders. Filenames supply labels only.
    for setting in SETTINGS:
        for trial in [1, 2, 3]:
            path = DATA / f"fan_{setting.lower()}_{trial:02d}.csv"
            try:
                features, spectrum = measure(path)
            except (OSError, ValueError) as exc:
                raise SystemExit(f"Could not read or validate {path}\n{exc}") from exc
            rows.append(dict(file=path.name, setting=setting, trial=trial, **features))
            spectra.append(spectrum)
    table = pd.DataFrame(rows)
    methods = {"RMS_only": ["combined_g"], "Axes_FFT": AXES + ["peak_hz"]}
    out = DATA / datetime.now().strftime("classification_%Y%m%d_%H%M%S_%f")
    out.mkdir()
    for name, columns in methods.items():
        table[name] = predict(table, columns)
        matrix = pd.crosstab(table.setting, table[name]).reindex(
            index=SETTINGS, columns=SETTINGS + ["TIE"], fill_value=0)
        matrix.to_csv(out / f"{name}_confusion.csv")
    table.to_csv(out / "trial_predictions.csv", index=False, float_format="%.8f")
    chart(table, spectra, out)
    print("Every prediction uses the other two rounds for training.")
    print(table[["setting", "trial", "combined_g", "peak_hz", "peak_axis",
                 "RMS_only", "Axes_FFT"]].round({"combined_g": 5, "peak_hz": 2}).to_string(index=False))
    for name in methods:
        correct = table.setting == table[name]
        print(f"{name}: {correct.sum()}/12 correct ({correct.mean():.1%})")
    print("Ties count as misses. These are exploratory results for this setup.")
    print(f"Results saved in {out}")


if __name__ == "__main__":
    main()
