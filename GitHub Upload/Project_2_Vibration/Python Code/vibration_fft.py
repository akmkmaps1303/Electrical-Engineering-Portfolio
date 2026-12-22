import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Locate project data
project_folder = Path(__file__).resolve().parent.parent
data_folder = project_folder / "Data"

# Load your 910-sample recording
file_path = data_folder / "vibration_sampling_10ms.csv.csv"

data = pd.read_csv(file_path)

# Extract timestamps
time_ms = data["time_ms"].to_numpy()

# Calculate actual sampling frequency
time_intervals = np.diff(time_ms)

average_interval = np.mean(time_intervals)

fs = 1000 / average_interval

print(f"Sampling Frequency: {fs:.2f} Hz")

# Extract acceleration measurements
x = data["ax_g"].to_numpy()
y = data["ay_g"].to_numpy()
z = data["az_g"].to_numpy()

# Calculate the FFT of one acceleration axis
def calculate_fft(samples, sampling_rate):

    N = len(samples)

    # Remove constant acceleration
    centered = samples - np.mean(samples)

    # Apply a Hann window
    window = np.hanning(N)

    windowed = centered * window

    # Calculate FFT
    fft_values = np.fft.rfft(windowed)

    # Calculate corresponding frequencies
    frequencies = np.fft.rfftfreq(
        N,
        d=1 / sampling_rate
    )

    # Calculate amplitude spectrum
    amplitudes = (
        2 * np.abs(fft_values) / np.sum(window)
    )

    return frequencies, amplitudes


# Process each axis
freq_x, fft_x = calculate_fft(x, fs)
freq_y, fft_y = calculate_fft(y, fs)
freq_z, fft_z = calculate_fft(z, fs)

# Create frequency spectrum graph
plt.figure(figsize=(11, 6))

plt.plot(freq_x, fft_x, label="X-axis")
plt.plot(freq_y, fft_y, label="Y-axis")
plt.plot(freq_z, fft_z, label="Z-axis")

plt.xlabel("Frequency (Hz)")
plt.ylabel("Acceleration Amplitude (g)")

plt.title("ADXL345 Vibration Frequency Spectrum")

plt.xlim(0.5, 40)

plt.legend()
plt.grid(True)

plt.tight_layout()

# Save graph
graph_path = data_folder / "vibration_fft.png"

plt.savefig(graph_path, dpi=200)

print(f"Graph saved to: {graph_path}")

plt.show()