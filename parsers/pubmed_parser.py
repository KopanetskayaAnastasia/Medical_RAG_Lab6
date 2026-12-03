import xml.etree.ElementTree as ET
from datetime import datetime
from parsers.common import get
from models import Article, clean_text
from config import SEARCH_QUERIES, MAX_PER_QUERY, polite_sleep, logger

BASE = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"

def parse(max_per_query=MAX_PER_QUERY):
    results, seen = [], set()
    for query in SEARCH_QUERIES:
        response = get(BASE + "esearch.fcgi", {
            "db": "pubmed", "term": query, "retmax": max_per_query,
            "retmode": "json", "sort": "relevance"
        })
        if not response:
            continue
        ids = response.json().get("esearchresult", {}).get("idlist", [])
        if not ids:
            continue
        fetch = get(BASE + "efetch.fcgi", {
            "db": "pubmed", "id": ",".join(ids), "retmode": "xml"
        })
        if not fetch:
            continue
        try:
            root = ET.fromstring(fetch.content)
        except ET.ParseError:
            logger.warning("PubMed XML parse error")
            continue
        for item in root.findall(".//PubmedArticle"):
            pmid = item.findtext(".//PMID", default="")
            url = f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"
            if not pmid or url in seen:
                continue
            seen.add(url)
            title = clean_text(item.findtext(".//ArticleTitle", default=""))
            authors = []
            for author in item.findall(".//Author"):
                collective = author.findtext("CollectiveName")
                fore = author.findtext("ForeName", default="")
                last = author.findtext("LastName", default="")
                name = collective or " ".join(x for x in (fore, last) if x)
                if name:
                    authors.append(name)
            abstract_parts = [
                clean_text(x.text) for x in item.findall(".//Abstract/AbstractText")
                if x.text
            ]
            abstract = " ".join(abstract_parts)
            year_text = item.findtext(".//PubDate/Year")
            if not year_text:
                year_text = item.findtext(".//PubDate/MedlineDate", default="")[:4]
            try:
                year = int(year_text[:4]) if year_text else None
            except ValueError:
                year = None
            doi = ""
            for aid in item.findall(".//ArticleId"):
                if aid.attrib.get("IdType") == "doi":
                    doi = clean_text(aid.text)
                    break
            if title:
                results.append(Article(title, ", ".join(authors) or "Не указаны",
                    abstract, "", url, "PubMed", doi, year, False))
        polite_sleep()
    logger.info("PubMed: получено %d записей", len(results))
    return results
