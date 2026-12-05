# Vitality Project

Project for the Hardware 2 course  
**Group 9 · TXL24S1-A · 2024–2025**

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
