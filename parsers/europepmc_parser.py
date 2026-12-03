from parsers.common import get, html_to_text
from models import Article, clean_text
from config import SEARCH_QUERIES, MAX_PER_QUERY, polite_sleep, logger

API = "https://www.ebi.ac.uk/europepmc/webservices/rest"

def parse(max_per_query=MAX_PER_QUERY):
    results, seen = [], set()
    for query in SEARCH_QUERIES:
        response = get(API + "/search", {
            "query": query, "format": "json", "pageSize": max_per_query,
            "resultType": "core"
        })
        if not response:
            continue
        for item in response.json().get("resultList", {}).get("result", []):
            pmid = item.get("pmid", "")
            pmcid = item.get("pmcid", "")
            doi = item.get("doi", "")
            url = (f"https://europepmc.org/article/MED/{pmid}" if pmid
                   else f"https://doi.org/{doi}" if doi else item.get("authorString", ""))
            if not url or url in seen:
                continue
            seen.add(url)
            title = clean_text(item.get("title", ""))
            abstract = clean_text(item.get("abstractText", ""))
            full_text = ""
            if pmcid:
                xml_response = get(f"{API}/{pmcid}/fullTextXML")
                if xml_response:
                    full_text = html_to_text(xml_response.text)
                    # XML full-text is parsed through BeautifulSoup; metadata boilerplate is removed.
            try:
                year = int(item.get("firstPublicationDate", "")[:4])
            except (ValueError, TypeError):
                year = None
            if title:
                results.append(Article(title, clean_text(item.get("authorString", "")) or "Не указаны",
                    abstract, full_text, url, "Europe PMC", doi, year, bool(full_text)))
        polite_sleep()
    logger.info("Europe PMC: получено %d записей", len(results))
    return results
