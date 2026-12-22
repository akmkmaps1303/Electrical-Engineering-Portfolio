"""Run with py fan_trials.py in the same folder as vibration_logger.py.

Three rounds of OFF, LOW, MEDIUM, HIGH. The user sets the fan speed.
Expected input: time_ms,ax_g,ay_g,az_g at 11 ms intervals.
Only complete trials are saved. Existing CSV files are never overwritten.
"""
import ast
import csv
import math
import statistics
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "Data"
HEADER = ["time_ms", "ax_g", "ay_g", "az_g"]
SPEEDS = ("off", "low", "medium", "high")
STEP_MS = 11
COUNT = 910  # 909 intervals x 11 ms = 9.999 seconds


def settings():
    # Read simple PORT and BAUD_RATE assignments without running the old logger.
    values = {"PORT": "COM3", "BAUD_RATE": 115200}
    old = HERE / "vibration_logger.py"
    if old.exists():
        try:
            tree = ast.parse(old.read_text(encoding="utf-8-sig"))
            for node in tree.body:
                if isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant):
                    for name in node.targets:
                        if isinstance(name, ast.Name) and name.id in values:
                            values[name.id] = node.value.value
        except (OSError, SyntaxError, UnicodeError):
            print("Could not read old settings. Using defaults.")
    return str(values["PORT"]), int(values["BAUD_RATE"])


def read_sample(line):
    if not line.endswith(b"\n"):
        return None
    try:
        t, x, y, z = line.strip().split(b",")
        row = (int(t), float(x), float(y), float(z))
        return row if all(math.isfinite(v) for v in row) else None
    except (ValueError, OverflowError):
        return None


def check_units(rows):
    # The mounted accelerometer should measure roughly 1 g including gravity.
    gravity = math.hypot(*(statistics.mean(r[j] for r in rows) for j in (1, 2, 3)))
    if not 0.5 < gravity < 1.5:
        raise ValueError("Expected acceleration in g including gravity. Check the ESP32 output.")


def record(board):
    print("Settling for 5 seconds. Leave the fan and desk still.")
    time.sleep(5)
    board.reset_input_buffer()
    board.readline()  # A buffer reset can leave part of a line. Start after its newline.
    print("Recording for about 10 seconds...")
    rows = []
    deadline = time.monotonic() + 17
    while time.monotonic() < deadline:
        sample = read_sample(board.readline())
        if sample is None:
            continue
        if rows and sample[0] - rows[-1][0] != STEP_MS:
            print("Timing gap. Restarting the continuous sample window.")
            rows.clear()
        rows.append(sample)
        if len(rows) == COUNT:
            check_units(rows)
            return rows
    raise ValueError("No complete trial. Expected time_ms,ax_g,ay_g,az_g every 11 ms. "
                     "Check the port, baud rate and ESP32 output, then rerun.")


def previous(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream)
        if next(reader, None) != HEADER:
            raise ValueError(f"Unexpected columns in {path.name}. Existing file kept.")
        rows = [read_sample((",".join(row) + "\n").encode()) for row in reader]
    if (len(rows) != COUNT or None in rows or
            any(b[0] - a[0] != STEP_MS for a, b in zip(rows, rows[1:]))):
        raise ValueError(f"Check {path.name} before continuing. Existing file kept.")
    check_units(rows)
    return rows


def save(path, rows):
    # Exclusive mode protects earlier trials.
    with path.open("x", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(HEADER)
        writer.writerows(rows)


def combined_rms(rows):
    # Subtract the mean on each axis to remove the constant gravity component.
    axes = list(zip(*rows))[1:]
    return math.sqrt(sum(statistics.pvariance(axis) for axis in axes))


def run(serial):
    DATA.mkdir(exist_ok=True)
    results = {speed: [] for speed in SPEEDS}
    port, baud = settings()
    print(f"Using {port} at {baud} baud. Files go to {DATA}")
    print("Select the speed yourself. Enter starts a trial. Q pauses between trials.")
    board = None
    try:
        for trial in range(1, 4):
            for speed in SPEEDS:
                path = DATA / f"fan_{speed}_{trial:02d}.csv"
                if path.exists():
                    rows = previous(path)
                    print(f"Reusing {path.name}")
                else:
                    answer = input(f"Round {trial}/3: Set fan to {speed.upper()}, then press Enter: ")
                    if answer.strip().lower() in ("q", "quit"):
                        print("Paused. Run the same command to resume.")
                        return
                    if board is None:
                        board = serial.Serial(port, baud, timeout=1)
                    rows = record(board)
                    save(path, rows)
                rms = combined_rms(rows)
                results[speed].append(rms)
                print(f"{path.name} | {len(rows)} samples | combined RMS {rms:.5f} g")
    finally:
        if board is not None:
            board.close()

    print("\nCombined vibration RMS (g) across three trials")
    print("Setting   Trial 1   Trial 2   Trial 3      Mean   Sample SD")
    for speed, values in results.items():
        numbers = [*values, statistics.mean(values), statistics.stdev(values)]
        print(f"{speed.upper():8}" + "".join(f"{v:10.5f}" for v in numbers))
    print("For spectra, run: py check_fan_runs.py")


if __name__ == "__main__":
    try:
        import serial
        run(serial)
    except ImportError:
        print("Install pyserial with: py -m pip install pyserial")
    except KeyboardInterrupt:
        print("\nStopped. Completed files stay in Data.")
    except OSError as error:
        print(f"Could not access port or file: {error}")
        print("Close Arduino Serial Monitor, Serial Plotter and any other logger. Check the port.")
    except ValueError as error:
        print(error)
