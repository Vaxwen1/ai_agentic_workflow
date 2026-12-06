from langchain.tools import tool
from html.parser import HTMLParser
from ddgs import DDGS
import requests
import json


MAX_PAGE_CHARS = 8000


class _TextExtractor(HTMLParser):
    SKIP_TAGS = {"script", "style", "noscript", "header", "footer", "nav", "svg"}

    def __init__(self):
        super().__init__()
        self.parts = []
        self.skip_depth = 0

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP_TAGS:
            self.skip_depth += 1

    def handle_endtag(self, tag):
        if tag in self.SKIP_TAGS and self.skip_depth > 0:
            self.skip_depth -= 1

    def handle_data(self, data):
        if self.skip_depth == 0 and data.strip():
            self.parts.append(data.strip())


@tool
def web_search(query: str, max_results: int = 5) -> str:
    """Searches the internet with DuckDuckGo. Input is a search query, output is a JSON list of results with title, url and snippet.
    Use fetch_url on a result url if the snippet is not enough to answer the question."""
    try:
        results = DDGS().text(query, max_results=max_results)
        return json.dumps(
            [{"title": r.get("title"), "url": r.get("href"), "snippet": r.get("body")} for r in results],
            indent=4,
        )
    except Exception as e:
        return f"Error: {e}"


@tool
def fetch_url(url: str) -> str:
    """Opens a web page and returns its readable text (truncated). Input is a full url taken from web_search results."""
    try:
        response = requests.get(url, timeout=15, headers={"User-Agent": "Mozilla/5.0"})
        response.raise_for_status()

        parser = _TextExtractor()
        parser.feed(response.text)
        text = "\n".join(parser.parts)

        if len(text) > MAX_PAGE_CHARS:
            text = text[:MAX_PAGE_CHARS] + "\n...[truncated]"
        return text
    except Exception as e:
        return f"Error: {e}"


tools = [web_search, fetch_url]
