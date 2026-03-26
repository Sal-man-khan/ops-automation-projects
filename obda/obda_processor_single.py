import os
import re
import time
import zipfile
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.service import Service
from selenium.webdriver.edge.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# =========================
# CONFIG
# =========================
DOWNLOADS_FOLDER = Path.home() / "Downloads"
BASE_OUTPUT_FOLDER = Path.home() / "Documents" / "OBDA"
OBDA_WEBSITE_BASE = "https://destination""
EDGE_DRIVER_PATH = r"C:\Path\To\msedgedriver.exe"  # Update if needed
EDGE_PROFILE_PATH = r"C:\Users\YourUsername\AppData\Local\Microsoft\Edge\User Data"  # Optional
EDGE_PROFILE_DIR = "Default"  # Optional

ZIP_PATTERN = re.compile(r"automation-([A-Za-z0-9]{10})\.zip$", re.IGNORECASE)
WAIT_TIMEOUT = 20


# =========================
# HELPERS
# =========================
def today_folder() -> Path:
    return BASE_OUTPUT_FOLDER / datetime.now().strftime("%Y-%m-%d")


def ensure_status_folders() -> None:
    for folder_name in ["pending", "complete", "errored"]:
        (today_folder() / folder_name).mkdir(parents=True, exist_ok=True)


def build_webdriver() -> webdriver.Edge:
    options = Options()
    if os.path.exists(EDGE_PROFILE_PATH):
        options.add_argument(f"--user-data-dir={EDGE_PROFILE_PATH}")
        options.add_argument(f"--profile-directory={EDGE_PROFILE_DIR}")

    service = Service(EDGE_DRIVER_PATH)
    return webdriver.Edge(service=service, options=options)


def extract_zip(zip_path: Path, destination: Path) -> None:
    with zipfile.ZipFile(zip_path, "r") as zip_ref:
        zip_ref.extractall(destination)


def sanitize_text(value: str) -> str:
    return re.sub(r"\s+", " ", value or "").strip()


def fetch_obda_id(driver: webdriver.Edge, automation_id: str) -> str:
    url = f"{OBDA_WEBSITE_BASE}{automation_id}"
    driver.get(url)

    wait = WebDriverWait(driver, WAIT_TIMEOUT)
    possible_selectors = [
        (By.XPATH, "//*[contains(text(),'OBDA ID')]"),
        (By.XPATH, "//*[contains(@class,'obda')]"),
        (By.TAG_NAME, "body"),
    ]

    for by, selector in possible_selectors:
        try:
            element = wait.until(EC.presence_of_element_located((by, selector)))
            text = sanitize_text(element.text)
            match = re.search(r"OBDA ID[:\s]*([A-Za-z0-9\-]+)", text, re.IGNORECASE)
            if match:
                return match.group(1)
        except Exception:
            continue

    raise ValueError(f"Could not extract OBDA ID for automation ID {automation_id}")


def run_batch_if_exists(folder: Path) -> None:
    batch_file = folder / "run-me.bat"
    if batch_file.exists():
        subprocess.run(["cmd", "/c", str(batch_file)], cwd=str(folder), check=False)


def has_output_documents(folder: Path) -> bool:
    return (folder / "output" / "documents").exists()


def move_folder(src: Path, dst: Path) -> None:
    if dst.exists():
        shutil.rmtree(dst)
    shutil.move(str(src), str(dst))


# =========================
# CORE PROCESSING
# =========================
def process_zip(zip_path: Path) -> None:
    print(f"[INFO] Processing: {zip_path.name}")
    ensure_status_folders()

    match = ZIP_PATTERN.match(zip_path.name)
    if not match:
        print(f"[SKIP] File does not match expected naming pattern: {zip_path.name}")
        return

    automation_id = match.group(1)
    temp_extract_folder = today_folder() / "pending" / f"automation-{automation_id}"
    driver = None

    try:
        temp_extract_folder.mkdir(parents=True, exist_ok=True)
        extract_zip(zip_path, temp_extract_folder)

        driver = build_webdriver()
        obda_id = fetch_obda_id(driver, automation_id)

        final_pending_folder = today_folder() / "pending" / obda_id
        if final_pending_folder.exists():
            shutil.rmtree(final_pending_folder)

        temp_extract_folder.rename(final_pending_folder)
        run_batch_if_exists(final_pending_folder)

        if has_output_documents(final_pending_folder):
            destination = today_folder() / "complete" / obda_id
            move_folder(final_pending_folder, destination)
            print(f"[DONE] Moved to complete: {destination}")
        else:
            destination = today_folder() / "errored" / obda_id
            move_folder(final_pending_folder, destination)
            print(f"[WARN] Moved to errored: {destination}")

    except Exception as exc:
        print(f"[ERROR] Failed processing {zip_path.name}: {exc}")
        if temp_extract_folder.exists():
            errored_destination = today_folder() / "errored" / temp_extract_folder.name
            move_folder(temp_extract_folder, errored_destination)

    finally:
        if driver:
            driver.quit()


# =========================
# WATCHDOG
# =========================
class ZipFileHandler(FileSystemEventHandler):
    def on_created(self, event) -> None:
        if event.is_directory:
            return

        path = Path(event.src_path)
        if path.suffix.lower() == ".zip":
            time.sleep(2)
            process_zip(path)


def main() -> None:
    ensure_status_folders()
    print(f"[INFO] Watching folder: {DOWNLOADS_FOLDER}")

    observer = Observer()
    observer.schedule(ZipFileHandler(), str(DOWNLOADS_FOLDER), recursive=False)
    observer.start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()


if __name__ == "__main__":
    main()
