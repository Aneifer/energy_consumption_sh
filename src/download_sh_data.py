"""Lädt Datensatz B (Verbrauch je Postleitzahl) von CKW Open Data herunter."""

import argparse
import re
import sys
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

# URL der Seite mit den Datensätzen. Die Links darauf sind relativ zu ihr.
# Die bekanntere Adresse open.data.axpo.com hat kein gültiges Zertifikat (Stand 12/2026).
PAGE_URL = "https://axsa4prod4publicdata4sa.blob.core.windows.net/%24web/index.html"
OUTPUT_DIR = Path("data/raw-data")
FILE_NAME = re.compile(r"ckw_opendata_smartmeter_dataset_b_(\d{6})\.csv\.gz")
TIMEOUT = 60


def find_files(html: str) -> dict[str, str]:
    """Liefert Dateiname und Download-Adresse aller Monate, der neueste zuerst."""
    panel = BeautifulSoup(html, "html.parser").find("div", id="dataset-b-panel")
    if panel is None:
        raise ValueError("Der Bereich für Datensatz B fehlt. Wurde die Seite umgebaut?")

    files = {}
    for row in panel.select("tbody tr"):
        name_cell = row.find("th", scope="row")
        link = row.find("a", href=True)
        if name_cell and link:
            name = name_cell.get_text(strip=True)
            # fullmatch verhindert, dass ein Name wie "../x" außerhalb des Zielordners landet.
            if FILE_NAME.fullmatch(name):
                files[name] = urljoin(PAGE_URL, link["href"])
    if not files:
        raise ValueError("Keine Dateien für Datensatz B gefunden. Wurde die Seite umgebaut?")
    return dict(sorted(files.items(), reverse=True))


def download(url: str, target: Path) -> None:
    response = requests.get(url, timeout=TIMEOUT)
    response.raise_for_status()
    target.write_bytes(response.content)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--months", type=int, help="nur die neuesten N Monate laden")
    args = parser.parse_args()
    if args.months is not None and args.months < 1:
        parser.error("--months muss mindestens 1 sein")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    try:
        response = requests.get(PAGE_URL, timeout=TIMEOUT)
        response.raise_for_status()
        for name, url in list(find_files(response.text).items())[: args.months]:
            print(f"Lade {name}")
            download(url, OUTPUT_DIR / name)
    except (requests.RequestException, ValueError) as error:
        # Lieber abbrechen, als das Modell mit unvollständigen Daten zu trainieren.
        sys.exit(f"Download fehlgeschlagen: {error}")


if __name__ == "__main__":
    main()
