from parsers.common import get
from models import Article, clean_text
from config import SEARCH_QUERIES, MAX_PER_QUERY, polite_sleep, logger

API = "https://api.crossref.org/works"

def parse(max_per_query=MAX_PER_QUERY):
    results, seen = [], set()
    for query in SEARCH_QUERIES:
        response = get(API, {"query": query, "rows": max_per_query,
                             "select": "DOI,title,author,abstract,URL,published-print,published-online,type"})
        if not response:
            continue
        for item in response.json().get("message", {}).get("items", []):
            doi = item.get("DOI", "")
            url = item.get("URL") or (f"https://doi.org/{doi}" if doi else "")
            if not url or url in seen:
                continue
            seen.add(url)
            titles = item.get("title") or []
            title = clean_text(titles[0] if titles else "")
            authors = []
            for a in item.get("author", []):
                name = " ".join(x for x in (a.get("given"), a.get("family")) if x)
                if name:
                    authors.append(name)
            abstract = clean_text(item.get("abstract", ""))
            date_parts = (item.get("published-print") or item.get("published-online") or {}).get("date-parts", [[]])[0]
            year = date_parts[0] if date_parts else None
            if title:
                results.append(Article(title, ", ".join(authors) or "Не указаны",
                    abstract, "", url, "Crossref", doi, year, False))
        polite_sleep()
    logger.info("Crossref: получено %d записей", len(results))
    return results
