import requests

from utilities import html_to_plain_text
"""
This file contains methods that will download privacy policies from the Wayback Machine.
"""


def download_privacy_policy(url, date=None):
    """
    This function will download a privacy policy given a URL and a date in YYYYMMDDhhmmss format.
    It uses the Wayback Machine availability API to find the closest snapshot, then fetches that snapshot.

    Args:
        url: The URL of the privacy policy to download.
        date: (optional) The timestamp to look up in Wayback (1-14 digits: YYYYMMDDhhmmss).
            If not provided, the most recently available capture in Wayback is returned.

    Returns:
        The downloaded privacy policy as a string.

    Raises:
        ValueError: If no archived snapshot is available for the given URL (and optional date).
    """
    api_url = "https://archive.org/wayback/available"
    params = {"url": url}
    if date is not None:
        params["timestamp"] = date

    # Making sure that the privacy policy exists
    # If so, we will get the URL of the snapshot
    response = requests.get(api_url, params=params)
    response.raise_for_status()
    data = response.json()

    print("data: ", data)
    try:
        closest = data["archived_snapshots"]["closest"]
    except (KeyError, TypeError):
        raise ValueError(f"No archived snapshot found for URL: {url}")

    if not closest.get("available", False):
        raise ValueError(f"No archived snapshot found for URL: {url}")

    # Use the URL of the snapshot to download the privacy policy
    snapshot_url = closest["url"]
    snapshot_response = requests.get(snapshot_url)
    snapshot_response.raise_for_status()
    return html_to_plain_text(snapshot_response.text)


if __name__ == "__main__":
    url = "https://o16iapps.com/ovulation/privacy"
    date = "20250119"
    try:
        policy = download_privacy_policy(url, date)
        print(policy)
    except ValueError as e:
        print(e)