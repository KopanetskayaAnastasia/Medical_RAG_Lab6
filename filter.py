import re
from collections import Counter
from config import RELEVANCE_TERMS

def norm(value):
    return " ".join(re.sub(r"[^a-zа-я0-9 ]", " ", (value or "").lower()).split())

def filter_articles(articles):
    kept, seen_doi, seen_url, seen_title = [], set(), set(), set()
    stats = Counter()
    details = []
    for a in articles:
        if not a.title.strip() or not a.url.strip() or not (a.abstract.strip() or a.full_text.strip()):
            stats["missing"] += 1
            details.append((a.title or "(без названия)", "пропуск обязательных данных"))
            continue

        url_key = a.url.rstrip("/").lower()
        doi_key = norm(a.doi)
        title_key = norm(a.title)
        if url_key in seen_url or (doi_key and doi_key in seen_doi) or title_key in seen_title:
            stats["duplicates"] += 1
            details.append((a.title, "дубликат URL/DOI/названия"))
            continue

        combined = f"{a.title} {a.abstract} {a.full_text}".lower()
        if len(combined) < 120:
            stats["noise"] += 1
            details.append((a.title, "слишком мало содержательной информации"))
            continue

        if not any(term in combined for term in RELEVANCE_TERMS):
            stats["noise"] += 1
            details.append((a.title, "не обнаружены тематические термины"))
            continue

        seen_url.add(url_key)
        seen_title.add(title_key)
        if doi_key:
            seen_doi.add(doi_key)
        kept.append(a)
    return {
        "kept": kept,
        "removed_missing": stats["missing"],
        "removed_duplicates": stats["duplicates"],
        "removed_noise": stats["noise"],
        "details": details,
        "raw_count": len(articles),
    }
