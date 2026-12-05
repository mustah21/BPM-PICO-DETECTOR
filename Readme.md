# Vitality Project

A heart rate monitor built on the Raspberry Pi Pico W for the Hardware 2 course.  
2024–2025

The device samples a pulse sensor at 250 Hz, detects heartbeats, blinks an LED and shows the results on an OLED display.

## Features

- Live BPM with a beating heart icon and pulse graph
- Heart rate variability analysis (mean PPI, SDNN, RMSSD)
- Measurement history stored on the Pico
- Menu controlled with a rotary encoder

## Project files

Each main class is kept in its own file.

| File | Contents |
|---|---|
| `main.py` | `Menusystem`: menu, screens and program start |
| `HeartBeatDetector.py` | `HeartbeatDetector`: sampling, beat detection, BPM and artifact filtering |
| `HRVAnalyzer.py` | `HRVAnalyzer`: HRV calculation and history |
| `Rotary.py` | `Rotary`: rotary encoder rotation and button |
| `Button.py` | Button handling |
| `led.py` | LED control |
| `Timer.py` | Timing helpers |
| `fifo.py` | FIFO buffer |
| `filefifo.py` | FIFO that reads data from a file |
| `piotimer.py` | Hardware timer using the Pico's PIO |
| `history.txt` | Saved measurement results |
| `lib/` | External libraries (`ssd1306`, `umqtt.simple`, `ssl`) |

## Prerequisites

- **Git**
- **Python**, available in your PATH. Verify with:
  ```bash
  python --version    # or: python3 --version
  ```
- **mpremote**:
  ```bash
  pip install mpremote    # or: python -m pip install mpremote
  ```
  On newer Ubuntu versions, use `pipx install mpremote`.

## Setting up the Pico

1. Open a terminal, `cd` to where you want the project, and clone it:
   ```bash
   git clone --recurse-submodules https://github.com/mustah21/BPM-PICO-DETECTOR.git
   cd BPM-PICO-DETECTOR
   ```
2. Connect the Pico via USB.
3. Go to the `installers` directory and run the installer:
   ```bash
   cd installers
   .\install.cmd     # Windows (PowerShell or cmd)
   ./install.sh      # Linux, macOS or Git Bash
   ```

## Updating submodules

The repository stores a specific commit ID for each submodule, so new changes in a submodule are not applied automatically. To fetch the latest version:

```bash
git submodule update --recursive --remote
```

Running `git diff` now shows one changed line per updated submodule: its commit ID. To apply the update to the remote repository, commit and push it:

```bash
git add <submodule-path>
git commit -m "Update submodule"
git push
```
