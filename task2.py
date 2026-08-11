from pathlib import Path

import csv
import requests
from bs4 import BeautifulSoup


TARGET_PAGE = "https://quotes.toscrape.com/"
OUTPUT_FILE = Path("scraped_data.csv")
REQUEST_TIMEOUT = 15


def download_page(address):
    try:
        result = requests.get(
            address,
            timeout=REQUEST_TIMEOUT,
            headers={"User-Agent": "TaskScraper/1.0"}
        )
        result.raise_for_status()
        return result.text

    except requests.RequestException as error:
        print(f"Unable to retrieve the webpage: {error}")
        return None


def collect_quotes(html_content):
    document = BeautifulSoup(html_content, "html.parser")
    quote_blocks = document.select("span.text")

    extracted = []

    for block in quote_blocks:
        text = block.get_text(" ", strip=True)

        if text:
            extracted.append(text)

    return extracted


def export_quotes(items, destination):
    with destination.open(
        mode="w",
        newline="",
        encoding="utf-8"
    ) as csv_file:

        output = csv.writer(csv_file)
        output.writerow(["Quote"])
        output.writerows((item,) for item in items)


def start_scraping():
    print("Starting quote collection...")

    page_source = download_page(TARGET_PAGE)

    if page_source is None:
        return

    quote_list = collect_quotes(page_source)

    if not quote_list:
        print("No quotes were found on the webpage.")
        return

    try:
        export_quotes(quote_list, OUTPUT_FILE)
        print(f"Collected {len(quote_list)} quotes.")
        print(f"Results saved in: {OUTPUT_FILE}")

    except OSError as error:
        print(f"Could not create the CSV file: {error}")


if __name__ == "__main__":
    start_scraping()
