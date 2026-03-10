"""
Download website content from https://onlinekura.com/
using Scrapling's Spider framework.

This script crawls the site, follows internal links,
and saves all page content to JSON and individual HTML/MD files.
"""

import os
from urllib.parse import urlparse

from scrapling.spiders import Spider, Response


OUTPUT_DIR = "onlinekura_output"


class OnlineKuraSpider(Spider):
    name = "onlinekura"
    start_urls = ["https://onlinekura.com/"]
    concurrent_requests = 3
    allowed_domains = ["onlinekura.com"]

    async def parse(self, response: Response):
        # Extract page info
        title = response.css("title::text").get() or "No Title"
        yield {
            "url": response.url,
            "title": title.strip(),
            "text_content": response.get_all_text(separator="\n", strip=True),
        }

        # Follow all internal links
        for link in response.css("a"):
            href = link.attrib.get("href", "")
            if not href or href.startswith(("#", "javascript:", "mailto:", "tel:")):
                continue

            parsed = urlparse(href)
            # Only follow links to the same domain or relative links
            if parsed.netloc and parsed.netloc not in ("onlinekura.com", "www.onlinekura.com"):
                continue

            yield response.follow(href, callback=self.parse)


if __name__ == "__main__":
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    print("Starting crawl of https://onlinekura.com/ ...")
    print(f"Output directory: {OUTPUT_DIR}/")
    print()

    result = OnlineKuraSpider().start()

    print(f"\n{'=' * 50}")
    print(f"Pages scraped : {result.stats.items_scraped}")
    print(f"Total requests: {result.stats.requests_count}")
    print(f"Time          : {result.stats.elapsed_seconds:.2f}s")
    print(f"Speed         : {result.stats.requests_per_second:.2f} req/s")
    print(f"{'=' * 50}\n")

    # Print scraped pages
    for i, item in enumerate(result.items, 1):
        print(f"  {i:>3}. {item['title']}")
        print(f"       {item['url']}")

    # Export all data to JSON
    output_json = os.path.join(OUTPUT_DIR, "onlinekura_pages.json")
    result.items.to_json(output_json, indent=True)
    print(f"\nAll data exported to {output_json}")

    # Save each page's text content to individual files
    for i, item in enumerate(result.items, 1):
        safe_name = item["url"].replace("https://", "").replace("http://", "")
        safe_name = safe_name.strip("/").replace("/", "_").replace("?", "_").replace("&", "_")
        if not safe_name:
            safe_name = "index"
        safe_name = safe_name[:100]  # Limit filename length

        txt_path = os.path.join(OUTPUT_DIR, f"{safe_name}.txt")
        with open(txt_path, "w", encoding="utf-8") as f:
            f.write(f"URL: {item['url']}\n")
            f.write(f"Title: {item['title']}\n")
            f.write(f"{'=' * 50}\n\n")
            f.write(item.get("text_content", ""))

    print(f"Individual page files saved to {OUTPUT_DIR}/")
