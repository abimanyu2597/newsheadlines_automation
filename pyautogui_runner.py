import time
import datetime as dt
import subprocess
from pathlib import Path

import pyautogui as pg

pg.FAILSAFE = True
pg.PAUSE = 0.15

ROOT = Path(__file__).parent
ARTIFACTS = ROOT / "artifacts"
OUTPUTS = ROOT / "outputs"
ARTIFACTS.mkdir(exist_ok=True)
OUTPUTS.mkdir(exist_ok=True)

def ts():
    return dt.datetime.now().strftime("%Y%m%d_%H%M%S")

def snap(label: str):
    out = ARTIFACTS / f"{label}_{ts()}.png"
    pg.screenshot(str(out))
    return out

def open_terminal():
    # Spotlight -> Terminal
    pg.hotkey("command", "space")
    pg.typewrite("Terminal", interval=0.02)
    pg.press("enter")
    time.sleep(1.5)

def run_scraper():
    """
    Run scraper via subprocess (more reliable than typing commands).
    Still using PyAutoGUI to automate the user-visible flow + screenshots.
    """
    snap("before_run")

    # Use venv python explicitly
    venv_python = ROOT / ".venv" / "bin" / "python"
    cmd = [str(venv_python), str(ROOT / "scrape_headlines.py")]

    result = subprocess.run(cmd, capture_output=True, text=True)
    (ARTIFACTS / f"runner_stdout_{ts()}.log").write_text(result.stdout)
    (ARTIFACTS / f"runner_stderr_{ts()}.log").write_text(result.stderr)

    if result.returncode != 0:
        snap("run_failed")
        raise RuntimeError("Scraper failed. Check artifacts runner_stderr log.")

    snap("after_run")

def open_output_folder():
    # Open outputs folder in Finder
    subprocess.run(["open", str(OUTPUTS)])

def main():
    open_terminal()          # purely “automation feel”
    run_scraper()
    open_output_folder()
    print("✅ PyAutoGUI Assignment done: triggered pipeline + saved proof screenshots + opened outputs/")

if __name__ == "__main__":
    main()