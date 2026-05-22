import os
import time
from typing import Dict, List

from contentFromURL import download_url_as_text
from waybackMachine import download_privacy_policy
from appPoliciesFromCSV import (
    _output_path,
    download_policies_from_csv,
)

"""
Standalone tool for downloading privacy policies.
Assembles different ways policies can be downloaded.
"""


def download_policies_from_lists(
    app_id: str,
    current_urls: List[str],
    past_urls: List[str],
    output_dir: str,
    wayback_date: str = "20250119",
) -> None:
    """
    Download policy text from two URL lists.

    Current URLs are fetched live via download_url_as_text.
    Past URLs are fetched from the Wayback Machine via download_privacy_policy.

    Args:
        app_id: Identifier used for output file names.
        current_urls: URLs for current/live policies.
        past_urls: URLs for past/archived policies.
        output_dir: Directory to write output text files into.
        wayback_date: Wayback timestamp (YYYYMMDD) for past policy lookups.
    """
    os.makedirs(output_dir, exist_ok=True)

    def write_one(kind: str, url: str, idx: int, total: int) -> None:
        if kind == "current":
            text = download_url_as_text(url)
        else:
            text = download_privacy_policy(url, date=wayback_date)
            time.sleep(5)
        out_path = _output_path(output_dir, app_id, kind, idx, total)
        with open(out_path, "w", encoding="utf-8") as out_f:
            out_f.write(text)

    try:
        for i, url in enumerate(current_urls, start=1):
            write_one("current", url, i, len(current_urls))
        for i, url in enumerate(past_urls, start=1):
            write_one("past", url, i, len(past_urls))
    except Exception as e:
        print(f"Download failed (App ID {app_id}): {e}")


def _prompt_list_download() -> None:
    # App ID -> {"current": [...], "old": [...]}
    app_policy_urls: Dict[str, Dict[str, List[str]]] = {
        "com.example.app": {
            "current": ["https://example.com/privacy"],
            "old": ["https://example.com/old-privacy"],
        },
    }

    output_dir = input("Output directory: ").strip()

    for app_id, policies in app_policy_urls.items():
        current_urls = policies.get("current", [])
        past_urls = policies.get("old", [])
        if not current_urls and not past_urls:
            print(f"Skipping {app_id}: no URLs provided.")
            continue
        print(f"Downloading policies for {app_id}...")
        download_policies_from_lists(app_id, current_urls, past_urls, output_dir)


def _prompt_csv_download() -> None:
    csv_path = input("CSV path: ").strip()
    current_url_column = input(
        'Current URL column name (default: "Current ToS/User Agreement"): '
    ).strip() or "Current ToS/User Agreement"
    past_url_column = input(
        'Past URL column name (default: "Past ToS/User Agreement"): '
    ).strip() or "Past ToS/User Agreement"
    output_dir = input("Output directory: ").strip()

    download_policies_from_csv(
        csv_path, current_url_column, past_url_column, output_dir
    )


if __name__ == "__main__":
    print("Privacy Policy Downloader")
    print("  1. Download from URL lists")
    print("  2. Download from CSV")
    choice = input("Enter choice (1 or 2): ").strip()

    if choice == "1":
        _prompt_list_download()
    elif choice == "2":
        _prompt_csv_download()
    else:
        print("Invalid choice. Enter 1 or 2.")
