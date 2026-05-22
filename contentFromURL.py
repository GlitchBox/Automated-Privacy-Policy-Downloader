import requests
from utilities import html_to_plain_text


def download_url_as_text(url: str) -> str:
    """
    Download the content at the given URL and return it as plain text.

    Fetches the raw response (typically HTML), then converts it to human-friendly
    plain text using html_to_plain_text (script/style removed, block elements
    separated by newlines, inline by spaces, whitespace collapsed).

    Args:
        url: The URL to download (e.g. https://example.com/privacy).

    Returns:
        The page content as plain text, with no HTML tags.

    Raises:
        requests.RequestException: If the request fails (e.g. connection error,
            timeout, or HTTP 4xx/5xx response).
    """
    response = requests.get(url)
    response.raise_for_status()
    return html_to_plain_text(response.text)

if __name__ == "__main__":
    url = input("Enter the URL: ")
    output_file = input("Enter the output file path: ")
    text = download_url_as_text(url)
    with open(output_file, "w") as f:
        f.write(text)