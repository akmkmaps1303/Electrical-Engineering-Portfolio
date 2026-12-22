"""Save beside fan_trials.py and classify_fan.py. Run: py validate_fan.py
Fits three classifiers to the original 12 numbered trials, then evaluates
them on 12 new, separate recordings. The fan speed is set manually.
"""
from datetime import datetime
from pathlib import Path
import numpy as np
import pandas as pd
import fan_trials as logger
import classify_fan as analysis

DATA = Path(__file__).resolve().parent.parent / "Data"
METHODS = {"RMS_only": ["combined_g"],
           "Axes_FFT": ["x_g", "y_g", "z_g", "peak_hz"],
           "Peak_only": ["peak_hz"]}
# Vary the order between rounds so each condition occurs at different times.
ROUNDS = [("OFF", "LOW", "MEDIUM", "HIGH"),
          ("MEDIUM", "HIGH", "OFF", "LOW"),
          ("HIGH", "MEDIUM", "LOW", "OFF")]


def training_set():
    rows = []
    for setting in analysis.SETTINGS:
        for trial in (1, 2, 3):
            path = DATA / f"fan_{setting.lower()}_{trial:02d}.csv"
            features, _ = analysis.measure(path)
            rows.append(dict(file=path.name, setting=setting, trial=trial, **features))
    return pd.DataFrame(rows)


def fit(table, columns):
    """Learn the scale and mean of each setting from the original data only."""
    scale = table[columns].std(ddof=0).to_numpy(copy=True)
    scale = np.where(scale < 1e-12, 1.0, scale)
    centers = table.groupby("setting")[columns].mean().loc[analysis.SETTINGS].to_numpy()
    return columns, scale, centers


def guess(features, model):
    columns, scale, centers = model
    point = np.array([features[c] for c in columns])
    distance = np.linalg.norm((point - centers) / scale, axis=1)
    nearest = np.flatnonzero(np.isclose(distance, distance.min(), rtol=1e-10, atol=1e-12))
    return analysis.SETTINGS[nearest[0]] if len(nearest) == 1 else "TIE"


def report(table, title):
    print("\n" + title)
    for name in METHODS:
        correct = (table[name] == table["setting"]).sum()
        print(f"{name:10}  {correct}/{len(table)} correct ({correct/len(table):.1%})")


def main():
    train = training_set()
    for name, columns in METHODS.items():
        train[name] = analysis.predict(train, columns)
    report(train, "Original 12 trials | leave one round out (exploratory)")
    models = {name: fit(train, columns) for name, columns in METHODS.items()}

    # Resume an unfinished session if the original training measurements match.
    folders = sorted(DATA.glob("validation_*"))
    if folders and not (folders[-1] / "summary.csv").exists():
        out = folders[-1]
        if (out / "training.csv").read_text(encoding="utf-8") != train.to_csv(index=False,lineterminator="\n"):
            raise ValueError("Training data changed. Keep the prior folder and rename it to archive_old before restarting.")
        print("Resuming the incomplete session.")
    else:
        out = DATA / datetime.now().strftime("validation_%Y%m%d_%H%M%S_%f")
        out.mkdir()
        train.to_csv(out / "training.csv", index=False, lineterminator="\n")
    print(f"New validation data: {out}")
    print("Use the fan button to set each requested speed. Press Enter once ready, or Q to pause.")
    port, baud = logger.settings()
    results = []
    board = None
    try:
        for number, order in enumerate(ROUNDS, 1):
            for setting in order:
                path = out / f"test_{setting.lower()}_{number:02d}.csv"
                if not path.exists():
                    reply = input(f"Round {number}/3 | Set fan to {setting} and press Enter: ")
                    if reply.strip().lower() in ("q", "quit"):
                        print("Paused. Run py validate_fan.py to resume.")
                        return
                    if board is None:
                        import serial
                        board = serial.Serial(port, baud, timeout=1)
                    samples = logger.record(board)
                    temp = path.with_suffix(".part")
                    # fan_trials.save refuses to overwrite an existing file.
                    if temp.exists():
                        temp = path.with_suffix("." + datetime.now().strftime("%H%M%S%f") + ".part")
                    logger.save(temp, samples)
                    temp.rename(path)
                features, _ = analysis.measure(path)
                predictions = {name: guess(features, model) for name, model in models.items()}
                results.append(dict(file=path.name, setting=setting, trial=number, **features, **predictions))
                print(f"Checked {len(results)}/12 | {path.name}")
    finally:
        if board is not None:
            board.close()

    test = pd.DataFrame(results)
    test.to_csv(out / "predictions.csv", index=False)
    print(test[["setting","trial","peak_hz",*METHODS]].round(2).to_string(index=False))
    report(test, "NEW validation trials | models fixed before testing")
    scores = []
    for name in METHODS:
        correct = int((test[name] == test.setting).sum())
        scores.append(dict(method=name, correct=correct, total=len(test), accuracy=correct/len(test)))
    pd.DataFrame(scores).to_csv(out / "summary.csv", index=False)
    print(f"Ties count as misses. Results: {out}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nPaused. Run py validate_fan.py to resume.")
    except (OSError, ValueError) as error:
        print(error)
        print("Check the numbered CSVs and ESP32 port. Close Arduino Serial Monitor before recording.")
