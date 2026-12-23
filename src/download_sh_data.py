"""Download dataset B (consumption per postal code) from CKW Open Data."""

import argparse
import re
import sys
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

# open.data.axpo.com shows the same page but has no valid certificate (December 2026).
PAGE_URL = "https://axsa4prod4publicdata4sa.blob.core.windows.net/%24web/index.html"
OUTPUT_DIR = Path("data/raw-data")
FILE_NAME = re.compile(r"ckw_opendata_smartmeter_dataset_b_(\d{6})\.csv\.gz")
TIMEOUT = 60


def find_files(html: str) -> dict[str, str]:
    """Return file name and download URL of every month, newest first."""
    panel = BeautifulSoup(html, "html.parser").find("div", id="dataset-b-panel")
    if panel is None:
        raise ValueError("Section for dataset B is missing. Has the page changed?")

    files = {}
    for row in panel.select("tbody tr"):
        name_cell = row.find("th", scope="row")
        link = row.find("a", href=True)
        if name_cell and link:
            name = name_cell.get_text(strip=True)
            # fullmatch rejects names like "../x" that would leave the target folder.
            if FILE_NAME.fullmatch(name):
                files[name] = urljoin(PAGE_URL, link["href"])
    if not files:
        raise ValueError("No files for dataset B found. Has the page changed?")
    return dict(sorted(files.items(), reverse=True))


def download(url: str, target: Path) -> None:
    response = requests.get(url, timeout=TIMEOUT)
    response.raise_for_status()
    target.write_bytes(response.content)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--months", type=int, help="only download the latest N months")
    args = parser.parse_args()
    if args.months is not None and args.months < 1:
        parser.error("--months must be at least 1")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    try:
        response = requests.get(PAGE_URL, timeout=TIMEOUT)
        response.raise_for_status()
        for name, url in list(find_files(response.text).items())[: args.months]:
            print(f"Downloading {name}")
            download(url, OUTPUT_DIR / name)
    except (requests.RequestException, ValueError) as error:
        sys.exit(f"Download failed: {error}")


if __name__ == "__main__":
    main()
