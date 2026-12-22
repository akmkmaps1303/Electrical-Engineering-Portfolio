# Classifying fan speed from vibration

Can an accelerometer on a desk fan’s base distinguish OFF, LOW, MEDIUM and HIGH? I built an ESP32 data logger and compared three nearest-centroid classifiers. The model that used vibration strength on each axis and the strongest frequency peak correctly classified **11 of 12 new recordings (91.7%)**. Its only error was calling HIGH trial 3 LOW.

<p align="center">
  <img src="Images/prototype.jpg" alt="ESP32 wired to the sensor on the pink fan base" width="31%">
  <img src="Images/sensor_mount.jpg" alt="ADXL345 attached to the stationary base" width="31%">
  <img src="Images/system_operation.jpg" alt="Prototype beside a laptop showing the saved vibration spectra" width="31%">
</p>

## Results

Each dataset contains three recordings per setting. In the original set, I trained on two rounds and tested on the remaining round, rotating through all three. I then fit the models on all 12 original recordings and kept them fixed while collecting 12 new recordings in varied order.

| Model inputs | Original cross-validation | New validation trials |
| --- | ---: | ---: |
| Combined RMS | 7/12 (58.3%) | 10/12 (83.3%) |
| **RMS on X, Y and Z plus peak frequency** | **10/12 (83.3%)** | **11/12 (91.7%)** |
| Peak frequency alone | 12/12 (100%) | 9/12 (75.0%) |

I tried frequency alone after inspecting the original data, so its first score is exploratory. On the new recordings, it classified every HIGH trial as LOW. The strongest peaks for HIGH moved from 29.47–30.67 Hz to 34.87–35.26 Hz, inside the original LOW range of 34.57–36.86 Hz. Adding the three axis measurements helped distinguish two of those trials.

![Ranges and means of the measured peak frequencies for all four settings](Images/peak_comparison.png)

[Trial summary](Data/trial_summary.csv) · [Excel results and confusion matrix](Data/Fan_Vibration_Results.xlsx)

## Hardware and acquisition

An ADXL345 on the stationary fan base measured vibration along three axes. An ESP32 read the sensor over I²C and sent timestamps and acceleration in g to a laptop over USB serial. The operator selected the fan speed manually.

![Signal connections between the ESP32 and the ADXL345](Circuit%20Diagram/ESP32_ADXL345_Wiring.png)

The [Arduino sketch](Arduino%20Code/ADXL345_Fast_CSV_Stream/ADXL345_Fast_CSV_Stream.ino) configures a nominal 100 Hz sensor output rate. The recorded timestamps were 11 ms apart, giving an effective logging rate of **90.91 samples/s**. After five seconds for the fan to settle, the logger collected 910 consecutive readings per trial, spanning 9.999 seconds. A timing gap restarted the recording window.

## Signal processing

1. Subtract the mean of each axis to remove its steady offset, including the static component of gravity.
2. Calculate root mean square (RMS) acceleration for each centered axis. The combined RMS is the square root of the sum of the three squared RMS values.
3. Apply a Hann window and a real fast Fourier transform (FFT). Find the largest amplitude across all axes from 0.5 to 40 Hz.
4. Scale the features by their training-set standard deviations. Assign each recording to the closest setting mean by Euclidean distance. Count ties as misses.

## Review the results without hardware

From the folder containing this README, run the following commands in Windows PowerShell.

```powershell
py -m pip install -r requirements.txt
py "Python Code/review_results.py"
```

The [review script](Python%20Code/review_results.py) recounts correct predictions and regenerates the frequency comparison from the rounded trial summary. The summary comes from the terminal output. The original peak-only predictions were reconstructed using the displayed frequencies. Blank validation RMS and axis fields were absent from the displayed output. The raw accelerometer time series are separate from this summary and are required to recompute the FFTs and retrain the classifiers.

## Collect a new dataset

Use a fresh copy of the project to keep new trials separate. Install the Python dependencies above. Open the sketch in Arduino IDE and select the appropriate ESP32 board and serial port. The included sketch was transcribed from the working firmware screenshots. If the device is already streaming `time_ms,ax_g,ay_g,az_g` at 115200 baud, keep the installed firmware.

Close Serial Monitor before recording. The [logger](Python%20Code/fan_trials.py) defaults to COM3 at 115200 baud. Update the port in its settings function if needed. Follow each prompt to set the fan manually.

```powershell
py "Python Code/fan_trials.py"
py "Python Code/classify_fan.py"
py "Python Code/validate_fan.py"
```

- The logger saves 12 numbered CSVs under `Data`. Press Q at a trial prompt to pause and rerun to resume.
- [Classification](Python%20Code/classify_fan.py) reads those CSVs and saves the first two models’ predictions, confusion matrices and spectra. To reuse existing recordings, place the 12 numbered files directly in `Data` and skip the logger. The plot uses a shared scale based on all 12 trials. The laptop photo shows an earlier plot with clipped peaks.
- [Validation](Python%20Code/validate_fan.py) compares all three models on new recordings and saves the results in a separate timestamped folder.

## Limits and next experiment

These results describe one fan, one mounting arrangement and three validation trials per setting. One additional error changes the overall score by 8.3 percentage points. A measured peak can include aliasing or harmonics, so it cannot establish motor RPM by itself. The cause of the HIGH frequency shift remains open.

A follow-up experiment would record fan RPM independently, repeat the test after remounting the sensor and evaluate the same fixed models on a second fan.
