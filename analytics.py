from collections import Counter
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from config import CHARTS_DIR

def build_analytics(rows, filtering):
    df = pd.DataFrame(rows)
    if df.empty:
        df = pd.DataFrame(columns=["source", "publication_year", "text_length", "full_text_available"])
    source_counts = df["source"].value_counts().to_dict() if not df.empty else {}
    year_counts = df["publication_year"].dropna().astype(int).value_counts().sort_index().to_dict() if not df.empty else {}
    text_availability = {
        "Полный текст доступен": int(df["full_text_available"].fillna(0).sum()) if not df.empty else 0,
        "Только метаданные/аннотация": int((1 - df["full_text_available"].fillna(0)).sum()) if not df.empty else 0
    }
    categories = Counter()
    from config import RELEVANCE_TERMS
    for row in rows:
        text = f'{row.get("title","")} {row.get("abstract","")} {row.get("full_text","")}'.lower()
        matched = False
        for term in RELEVANCE_TERMS:
            if term in text:
                # Объединяем синонимичные термины в исследовательские категории.
                if "query" in term or "запрос" in term:
                    categories["Методы переформулировки запросов"] += 1
                elif "medical" in term or "clinical" in term or "медицин" in term or "клиничес" in term:
                    categories["Медицинский NLP и клинические системы"] += 1
                else:
                    categories["RAG и информационный поиск"] += 1
                matched = True
                break
        if not matched:
            categories["Прочие тематические работы"] += 1

    def bar_chart(data, title, filename, xlabel):
        plt.figure(figsize=(9, 5))
        if data:
            plt.bar([str(k) for k in data.keys()], list(data.values()))
        else:
            plt.text(0.5, 0.5, "Нет данных", ha="center", va="center")
        plt.title(title)
        plt.xlabel(xlabel)
        plt.ylabel("Количество публикаций")
        plt.xticks(rotation=25, ha="right")
        plt.tight_layout()
        plt.savefig(CHARTS_DIR / filename, dpi=150)
        plt.close()

    bar_chart(source_counts, "Распределение публикаций по источникам", "sources.png", "Источник")
    bar_chart(year_counts, "Распределение публикаций по годам", "years.png", "Год")
    filter_data = {
        "Собрано": filtering["raw_count"],
        "Осталось": len(filtering["kept"]),
        "Удалено": filtering["removed_missing"] + filtering["removed_duplicates"] + filtering["removed_noise"]
    }
    bar_chart(filter_data, "Результаты фильтрации", "filtering.png", "Этап")
    bar_chart(text_availability, "Доступность полного текста", "full_text.png", "Тип доступности")

    return {
        "total": len(rows),
        "source_counts": source_counts,
        "year_counts": year_counts,
        "categories": dict(categories),
        "text_availability": text_availability,
        "filtering": {
            "raw": filtering["raw_count"],
            "missing": filtering["removed_missing"],
            "duplicates": filtering["removed_duplicates"],
            "noise": filtering["removed_noise"],
            "kept": len(filtering["kept"]),
        }
    }
