import pandas as pd
import numpy as np
from pathlib import Path

# Locate the Data folder
project_folder = Path(__file__).resolve().parent.parent
data_folder = project_folder / "Data"

# Find available CSV files
csv_files = sorted(data_folder.glob("*.csv"))

print("Available CSV files:")

for i, file in enumerate(csv_files, start=1):
    print(f"{i}. {file.name}")

if not csv_files:
    raise FileNotFoundError("No CSV files found in the Data folder.")

# Choose which file to analyze
choice = int(input("\nEnter the file number: "))

if choice < 1 or choice > len(csv_files):
    raise ValueError("Invalid file number.")

file_path = csv_files[choice - 1]

print(f"\nAnalyzing: {file_path.name}")

# Load the selected CSV
data = pd.read_csv(file_path)

# Extract timestamps
time_ms = data["time_ms"].to_numpy()

if len(time_ms) < 2:
    raise ValueError("At least two samples are required.")

# Calculate time intervals
time_differences = np.diff(time_ms)

average_interval = np.mean(time_differences)
minimum_interval = np.min(time_differences)
maximum_interval = np.max(time_differences)

# Calculate sampling frequency
sampling_frequency = 1000 / average_interval

print("\nADXL345 Sampling Analysis")
print("------------------------")

print(f"Total samples: {len(data)}")
print(f"Average interval: {average_interval:.3f} ms")
print(f"Minimum interval: {minimum_interval:.3f} ms")
print(f"Maximum interval: {maximum_interval:.3f} ms")
print(f"Estimated sampling rate: {sampling_frequency:.2f} Hz")
print(f"Nyquist frequency: {sampling_frequency / 2:.2f} Hz")
print(f"Repeated timestamps: {np.sum(time_differences == 0)}")