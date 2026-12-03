
from config import logger
from parsers.pubmed_parser import parse as parse_pubmed
from parsers.arxiv_parser import parse as parse_arxiv
from parsers.crossref_parser import parse as parse_crossref
from filter import filter_articles
from db import replace_all, fetch_all
from analytics import build_analytics
from make_html6 import generate


def main():
    logger.info("=== Запуск сбора научных публикаций ===")

    all_articles = []

    parsers = [
        ("PubMed", parse_pubmed),
        ("arXiv", parse_arxiv),
        ("Crossref", parse_crossref),
    ]

    for name, parser in parsers:
        logger.info("Сбор: %s", name)
        try:
            articles = parser()
            all_articles.extend(articles)
            logger.info("%s: получено %d записей", name, len(articles))
        except Exception as exc:
            logger.exception("Ошибка парсера %s: %s", name, exc)

    logger.info("Всего сырых записей: %d", len(all_articles))

    result = filter_articles(all_articles)

    logger.info(
        "Фильтрация: пропуски=%d, дубликаты=%d, шум=%d, осталось=%d",
        result["removed_missing"],
        result["removed_duplicates"],
        result["removed_noise"],
        len(result["kept"])
    )

    replace_all(result["kept"])

    rows = fetch_all()
    stats = build_analytics(rows, result)
    html_path = generate(rows, stats, result["details"])

    logger.info("Записей в SQLite: %d", len(rows))
    logger.info("HTML-страница создана: %s", html_path)
    logger.info("=== Работа завершена ===")


if __name__ == "__main__":
    main()
