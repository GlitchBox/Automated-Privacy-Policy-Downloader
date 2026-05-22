import csv
import os
import re
import time
from datetime import datetime
from typing import List, Optional, Tuple

from contentFromURL import download_url_as_text
from waybackMachine import download_privacy_policy
from utilities import read_row_urls


def _split_urls(cell_value: Optional[str]) -> List[str]:
    """
    Split a CSV cell that may contain multiple URLs separated by commas.

    Returns a list of stripped, non-empty URL strings.
    """
    if not cell_value:
        return []
    parts = [p.strip() for p in str(cell_value).split(",")]
    return [p for p in parts if p and not p == "N/A"]


def _output_path(output_dir: str, app_id: str, kind: str, idx: int, total: int) -> str:
    suffix = "" if total == 1 else f"_{idx}"
    return os.path.join(output_dir, f"{app_id}_{kind}{suffix}.txt")



def download_policies_from_csv(
    csv_path: str,
    current_url_column: str,
    past_url_column: str,
    output_dir: str,
    app_id_column: str = "App ID",
) -> None:
    """
    Download "current" and "past" policy text for each row in a CSV.

    Algorithm:
    - Read the CSV as a DictReader.
    - For each row, use `app_id_column` (default "App ID") to name outputs.
    - Read `current_url_column` and `past_url_column`, each of which may contain one
      or more URLs separated by commas.
    - Always download all "current" URLs via `download_url_as_text`.
    - For each "past" URL: if that exact URL also appears in the current URL list,
      download it via `download_privacy_policy` (Wayback); otherwise download it via
      `download_url_as_text`.
    - Write one output file per downloaded URL into `output_dir` using App ID and
      "current"/"past". If there are multiple URLs, add an index suffix:
      - `{AppID}_current.txt` or `{AppID}_current_1.txt`, `{AppID}_current_2.txt`, ...
      - `{AppID}_past.txt` or `{AppID}_past_1.txt`, `{AppID}_past_2.txt`, ...

    Notes:
    - Rows missing an App ID or missing BOTH URLs are skipped.
    - If one of the two URL fields is empty, only the non-empty one is downloaded.
    - Any per-row download failure is caught so the loop continues.

    Args:
        csv_path: Path to the input CSV file.
        current_url_column: Column name for the current policy URL.
        past_url_column: Column name for the past/older policy URL.
        output_dir: Directory to write output text files into.
        app_id_column: Column name containing the app identifier (default: "App ID").
    """
    os.makedirs(output_dir, exist_ok=True)

    with open(csv_path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row_idx, row in enumerate(reader, start=2):  # 1 = header
            app_id_raw = (row.get(app_id_column) or "").strip()
            if not app_id_raw:
                continue

            app_id = app_id_raw.strip() or "unknown"
            current_cell, past_cell = read_row_urls(row, current_url_column, past_url_column)
            current_urls = _split_urls(current_cell)
            past_urls = _split_urls(past_cell)

            if not current_urls and not past_urls:
                continue

            current_url_set = set(current_urls)

            def write_one(kind: str, url: str, idx: int, total: int) -> None:
                if kind == "current":
                    text = download_url_as_text(url)
                else:
                    if url in current_url_set:
                        text = download_privacy_policy(url, date="20250119")
                        # When using the Wayback Machine for a past URL, pause
                        # to avoid hammering the service.
                        time.sleep(5)
                    else:
                        text = download_url_as_text(url)
                out_path = _output_path(output_dir, app_id, kind, idx, total)
                with open(out_path, "w", encoding="utf-8") as out_f:
                    out_f.write(text)

            try:
                for i, url in enumerate(current_urls, start=1):
                    write_one("current", url, i, len(current_urls))
                for i, url in enumerate(past_urls, start=1):
                    write_one("past", url, i, len(past_urls))
            except Exception as e:
                # Keep going if a single row fails; include context in the error.
                print(f"Row {row_idx} (App ID {app_id}) failed: {e}")

if __name__ == "__main__":
    csv_path = "/path/to/privacy_policy_urls.csv"
    current_url_column = "Current ToS/User Agreement"
    past_url_column = "Past ToS/User Agreement"
    output_dir = "/path/to/output_dir"
    download_policies_from_csv(csv_path, current_url_column, past_url_column, output_dir)
