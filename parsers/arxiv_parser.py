import xml.etree.ElementTree as ET
from parsers.common import get, html_to_text
from models import Article, clean_text
from config import MAX_PER_QUERY, polite_sleep, logger

API = "https://export.arxiv.org/api/query"
NS = {"a": "http://www.w3.org/2005/Atom"}

QUERIES = [
    'all:"retrieval augmented generation"',
    'all:"query rewriting"',
    'all:"query expansion" AND all:medical',
    'all:"medical question answering"',
    'all:"clinical language model"',
]

def parse(max_per_query=MAX_PER_QUERY):
    results, seen = [], set()
    for query in QUERIES:
        response = get(API, {"search_query": query, "start": 0,
                             "max_results": max_per_query, "sortBy": "relevance"})
        if not response:
            continue
        try:
            root = ET.fromstring(response.content)
        except ET.ParseError:
            logger.warning("arXiv XML parse error")
            continue
        for entry in root.findall("a:entry", NS):
            title = clean_text(entry.findtext("a:title", default="", namespaces=NS))
            abstract = clean_text(entry.findtext("a:summary", default="", namespaces=NS))
            url = clean_text(entry.findtext("a:id", default="", namespaces=NS))
            if not title or not url or url in seen:
                continue
            seen.add(url)
            authors = [clean_text(a.findtext("a:name", default="", namespaces=NS))
                       for a in entry.findall("a:author", NS)]
            published = entry.findtext("a:published", default="", namespaces=NS)
            try:
                year = int(published[:4])
            except ValueError:
                year = None
            aid = url.rstrip("/").split("/")[-1]
            html = get(f"https://ar5iv.labs.arxiv.org/html/{aid}")
            full_text = html_to_text(html.text) if html else ""
            results.append(Article(title, ", ".join(x for x in authors if x) or "Не указаны",
                abstract, full_text, url, "arXiv", "", year, bool(full_text)))
        polite_sleep()
    logger.info("arXiv: получено %d записей", len(results))
    return results
