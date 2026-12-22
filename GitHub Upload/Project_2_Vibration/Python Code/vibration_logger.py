import serial
import time
import csv
from pathlib import Path

import matplotlib.pyplot as plt

# Serial settings
PORT = "COM3"
BAUD_RATE = 115200

# Record data for 10 seconds
DURATION = 10

# Save results in our Data folder
project_folder = Path(__file__).resolve().parent.parent
data_folder = project_folder / "Data"

data_folder.mkdir(exist_ok=True)

test_name = "fan_medium_retry"

csv_path = data_folder / (test_name + ".csv")
graph_path = data_folder / (test_name + ".png")

measurements = []

print("Connecting to ESP32...")

with serial.Serial(PORT, BAUD_RATE, timeout=1) as esp32:

    # Allow the ESP32 to restart
    time.sleep(2)
    esp32.reset_input_buffer()

    print("Recording acceleration data...")

    start_time = time.monotonic()

    while time.monotonic() - start_time < DURATION:

        line = esp32.readline().decode(
            "utf-8", errors="ignore"
        ).strip()

        parts = line.split(",")

        if len(parts) != 4:
            continue

        try:
            timestamp = int(parts[0])
            ax = float(parts[1])
            ay = float(parts[2])
            az = float(parts[3])

        except ValueError:
            continue

        measurements.append(
            [timestamp, ax, ay, az]
        )

print(f"Collected {len(measurements)} samples.")

if not measurements:
    raise RuntimeError("No valid acceleration samples received.")

# Save measurements to CSV
with open(csv_path, "w", newline="") as file:

    writer = csv.writer(file)

    writer.writerow([
        "time_ms", "ax_g", "ay_g", "az_g"
    ])

    writer.writerows(measurements)

print(f"Data saved to: {csv_path}")

# Prepare graph data
time_seconds = [
    (row[0] - measurements[0][0]) / 1000
    for row in measurements
]

x_values = [row[1] for row in measurements]
y_values = [row[2] for row in measurements]
z_values = [row[3] for row in measurements]

import numpy as np

# Convert measurements to NumPy arrays
x = np.array(x_values)
y = np.array(y_values)
z = np.array(z_values)

# Remove average acceleration from each axis
x_vibration = x - np.mean(x)
y_vibration = y - np.mean(y)
z_vibration = z - np.mean(z)

# Calculate vibration RMS
rms_x = np.sqrt(np.mean(x_vibration**2))
rms_y = np.sqrt(np.mean(y_vibration**2))
rms_z = np.sqrt(np.mean(z_vibration**2))

print(f"X-axis RMS: {rms_x:.5f} g")
print(f"Y-axis RMS: {rms_y:.5f} g")
print(f"Z-axis RMS: {rms_z:.5f} g")


# Plot acceleration
plt.figure(figsize=(11, 5))

plt.plot(time_seconds, x_values, label="X-axis")
plt.plot(time_seconds, y_values, label="Y-axis")
plt.plot(time_seconds, z_values, label="Z-axis")

plt.xlabel("Time (seconds)")
plt.ylabel("Acceleration (g)")

plt.title("ADXL345 Three-Axis Acceleration")

plt.legend()
plt.grid(True)

plt.tight_layout()
plt.savefig(graph_path, dpi=200)

plt.show()