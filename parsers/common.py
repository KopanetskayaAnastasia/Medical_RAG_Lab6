import requests
from bs4 import BeautifulSoup
from config import USER_AGENT, REQUEST_TIMEOUT, logger

SESSION = requests.Session()
SESSION.headers.update({"User-Agent": USER_AGENT})

def get(url, params=None, headers=None):
    try:
        response = SESSION.get(url, params=params, headers=headers, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        return response
    except requests.RequestException as exc:
        logger.warning("HTTP error for %s: %s", url, exc)
        return None

def html_to_text(html):
    soup = BeautifulSoup(html or "", "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "header", "form", "aside"]):
        tag.decompose()
    node = soup.find("article") or soup.find("main") or soup.body
    return " ".join(node.get_text(" ", strip=True).split()) if node else ""
