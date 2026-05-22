# Automated Privacy Policy Downloader

A standalone Python tool for downloading mobile app privacy policies (and similar terms-of-service pages) and saving them as plain text files. It supports fetching live pages from the web and archived snapshots from the [Internet Archive Wayback Machine](https://archive.org/web/).

Run the interactive entry point:

```bash
python main.py
```

You will be prompted to choose one of two download modes.

## Requirements

Install dependencies from `requirements.txt`:

```bash
pip install -r requirements.txt
```

### `requirements.txt`

| Package | Minimum version | Role in this project |
|---------|-----------------|----------------------|
| **requests** | 2.28.0 | HTTP client used to fetch live policy pages, query the Wayback Machine availability API, and download archived snapshots. |
| **beautifulsoup4** | 4.12.0 | Parses HTML returned by those requests and converts it to readable plain text (via `utilities.html_to_plain_text`). |

Both libraries are declared in `requirements.txt` so a single `pip install -r requirements.txt` sets up everything needed. The standard library modules used elsewhere (`csv`, `os`, `re`, `time`, etc.) ship with Python and are not listed there.

## Usage

### 1. Download from URL lists

Choose option **1** at the menu. This mode is driven by the `app_policy_urls` dictionary in `main.py` (`_prompt_list_download`). Each key is an app ID; each value is a small dictionary with two lists:

- **`current`** — live policy URLs, downloaded with `contentFromURL.download_url_as_text`
- **`old`** — older policy URLs, downloaded with `waybackMachine.download_privacy_policy` (Wayback Machine)

Before running, edit `app_policy_urls` in `main.py` with your apps and URLs:

```python
app_policy_urls: Dict[str, Dict[str, List[str]]] = {
    "com.example.app": {
        "current": ["https://example.com/privacy"],
        "old": ["https://example.com/old-privacy"],
    },
}
```

You will be asked for an output directory. The tool then downloads policies for every app in the dictionary.

**Output files** (one per URL), written under the output directory:

- `{AppID}_current.txt` or `{AppID}_current_1.txt`, `{AppID}_current_2.txt`, …
- `{AppID}_past.txt` or `{AppID}_past_1.txt`, `{AppID}_past_2.txt`, …

Past-policy downloads pause briefly (5 seconds) between Wayback requests to reduce load on the archive service.

You can also call the downloader programmatically:

```python
from main import download_policies_from_lists

download_policies_from_lists(
    app_id="com.example.app",
    current_urls=["https://example.com/privacy"],
    past_urls=["https://example.com/old-privacy"],
    output_dir="/path/to/output",
)
```

### 2. Download from CSV

Choose option **2** at the menu. This runs `appPoliciesFromCSV.download_policies_from_csv`, which reads a spreadsheet of apps and policy URLs.

You will be prompted for:

- Path to the CSV file
- Column name for current policy URLs (default: `Current ToS/User Agreement`)
- Column name for past policy URLs (default: `Past ToS/User Agreement`)
- Output directory

The CSV should include an **App ID** column (default name: `App ID`) used to name output files. Current and past URL cells may contain a single URL or several comma-separated URLs.

**How downloads are chosen per row:**

- **Current** URLs are always fetched live via `download_url_as_text`.
- **Past** URLs use the Wayback Machine (`download_privacy_policy`) when the same URL also appears in that row’s current URL list; otherwise they are fetched live. This matches cases where the “past” link is still the same URL but an older version should come from an archive.

Rows without an App ID, or with both URL fields empty, are skipped. Failures on one row do not stop processing of the rest.

Output naming matches mode 1: `{AppID}_current*.txt` and `{AppID}_past*.txt`.

## Project layout

| File | Purpose |
|------|---------|
| `main.py` | Interactive menu; list-based and CSV-based download orchestration |
| `appPoliciesFromCSV.py` | Batch download from a CSV file |
| `contentFromURL.py` | Fetch a live URL and return plain text |
| `waybackMachine.py` | Fetch an archived page via the Wayback Machine API |
| `utilities.py` | HTML-to-text conversion and CSV row helpers |
| `requirements.txt` | Third-party Python dependencies |

## Notes

- Downloaded content is stored as UTF-8 plain text with HTML tags and scripts stripped.
- Wayback lookups use a configurable date (default `20250119` in list mode). If no snapshot exists for a URL, that download raises an error; in CSV mode the row is logged and the script continues.
- Respect site terms of service and Wayback Machine usage guidelines when downloading at scale.
