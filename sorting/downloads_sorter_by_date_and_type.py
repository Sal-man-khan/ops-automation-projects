import shutil
from datetime import datetime
from pathlib import Path

DOWNLOADS_PATH = Path.home() / "Downloads"
BASE_OUTPUT = Path.home() / "Documents" / "SortedDownloads"

CATEGORIES = {
    "Documents": [".pdf", ".doc", ".docx", ".txt", ".xlsx", ".xls", ".csv"],
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".webp"],
    "Archives": [".zip", ".rar", ".7z"],
    "Installers": [".exe", ".msi", ".dmg", ".pkg"],
    "Code": [".py", ".js", ".json", ".html", ".css"],
    "Others": [],
}


def get_category(extension: str) -> str:
    extension = extension.lower()
    for category, extensions in CATEGORIES.items():
        if extension in extensions:
            return category
    return "Others"


def organize_downloads() -> None:
    today_str = datetime.now().strftime("%Y-%m-%d")

    for item in DOWNLOADS_PATH.iterdir():
        if item.is_dir():
            continue

        category = get_category(item.suffix)
        destination_folder = BASE_OUTPUT / today_str / category
        destination_folder.mkdir(parents=True, exist_ok=True)

        destination_path = destination_folder / item.name
        counter = 1
        while destination_path.exists():
            destination_path = destination_folder / f"{item.stem}_{counter}{item.suffix}"
            counter += 1

        shutil.move(str(item), str(destination_path))
        print(f"Moved {item.name} -> {destination_folder}")


if __name__ == "__main__":
    organize_downloads()
