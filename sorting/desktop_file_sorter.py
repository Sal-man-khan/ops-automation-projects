import shutil
from pathlib import Path

DESKTOP_PATH = Path.home() / "Desktop"

CATEGORIES = {
    "Documents": [".pdf", ".doc", ".docx", ".txt", ".rtf", ".xlsx", ".xls", ".csv", ".ppt", ".pptx"],
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".svg"],
    "Videos": [".mp4", ".mov", ".avi", ".mkv", ".wmv"],
    "Audio": [".mp3", ".wav", ".aac", ".flac"],
    "Archives": [".zip", ".rar", ".7z", ".tar", ".gz"],
    "Code": [".py", ".js", ".ts", ".html", ".css", ".json", ".java", ".cpp", ".c", ".sql"],
    "Others": [],
}


def get_category(extension: str) -> str:
    extension = extension.lower()
    for category, extensions in CATEGORIES.items():
        if extension in extensions:
            return category
    return "Others"


def organize_desktop() -> None:
    for item in DESKTOP_PATH.iterdir():
        if item.is_dir():
            continue

        category = get_category(item.suffix)
        destination_folder = DESKTOP_PATH / category
        destination_folder.mkdir(exist_ok=True)

        destination_path = destination_folder / item.name
        counter = 1
        while destination_path.exists():
            destination_path = destination_folder / f"{item.stem}_{counter}{item.suffix}"
            counter += 1

        shutil.move(str(item), str(destination_path))
        print(f"Moved {item.name} -> {category}/")


if __name__ == "__main__":
    organize_desktop()
