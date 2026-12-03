
from pathlib import Path
from html import escape
import json
import shutil
from config import BASE_DIR, OUTPUT_DIR, CHARTS_DIR


def generate(rows, stats, details):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Копируем графики в папку сайта
    site_charts_dir = OUTPUT_DIR / "charts"
    site_charts_dir.mkdir(parents=True, exist_ok=True)

    chart_files = [
        "sources.png",
        "years.png",
        "filtering.png",
        "full_text.png",
    ]

    for filename in chart_files:
        source = CHARTS_DIR / filename
        if source.exists():
            shutil.copy2(source, site_charts_dir / filename)

    def table_rows():
        out = []
        for r in rows:
            out.append(
                "<tr>"
                f"<td>{escape(str(r.get('title') or ''))}</td>"
                f"<td>{escape(str(r.get('author') or 'Не указаны'))}</td>"
                f"<td>{escape(str(r.get('abstract') or 'Нет аннотации')[:700])}</td>"
                f"<td>{escape(str(r.get('source') or ''))}</td>"
                f"<td>{escape(str(r.get('publication_year') or ''))}</td>"
                f"<td>{int(r.get('text_length') or 0)}</td>"
                f"<td>{'Да' if r.get('full_text_available') else 'Нет'}</td>"
                f"<td><a href='{escape(str(r.get('url') or ''), quote=True)}' target='_blank' rel='noopener'>Открыть</a></td>"
                "</tr>"
            )
        return "\n".join(out)

    detail_rows = "".join(
        f"<tr><td>{escape(str(title))}</td><td>{escape(str(reason))}</td></tr>"
        for title, reason in details
    ) or "<tr><td colspan='2'>Записи не удалялись</td></tr>"

    chart_imgs = ""
    for filename, caption in [
        ("sources.png", "Распределение по источникам"),
        ("years.png", "Распределение по годам"),
        ("filtering.png", "Результаты фильтрации"),
        ("full_text.png", "Доступность полного текста"),
    ]:
        chart_path = site_charts_dir / filename
        if chart_path.exists():
            chart_imgs += (
                f"<figure><img src='charts/{filename}' "
                f"alt='{caption}'><figcaption>{caption}</figcaption></figure>"
            )
        else:
            chart_imgs += f"<p>График «{caption}» пока не сформирован.</p>"

    html = f"""<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Научный мониторинг — Medical RAG</title>
<style>
body{{font-family:Arial,sans-serif;line-height:1.55;margin:0;background:#f4f6f9;color:#202633}}
header{{background:#183153;color:white;padding:28px 5%}} main{{max-width:1250px;margin:25px auto;padding:0 18px}}
section{{background:white;margin:18px 0;padding:22px;border-radius:12px;box-shadow:0 2px 8px #0001}}
h1,h2{{margin-top:0}} .cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px}}
.card{{background:#edf3fa;padding:15px;border-radius:9px}} .num{{font-size:27px;font-weight:bold}}
table{{border-collapse:collapse;width:100%;font-size:14px}} th,td{{border:1px solid #dce2e9;padding:9px;text-align:left;vertical-align:top}}
th{{background:#eaf0f6}} .scroll{{overflow-x:auto}} figure{{margin:10px 0 25px}} img{{max-width:100%;height:auto}} figcaption{{color:#586579}}
small{{color:#586579}} a{{color:#145da0}}
</style></head><body>
<header><h1>Научный мониторинг по теме медицинской RAG-системы</h1>
<p>Исследование влияния методов переформулировки запроса на клиническую релевантность ответа в русскоязычной медицинской RAG-системе</p></header>
<main>
<section><h2>1. Постановка задачи</h2>
<p>Автоматизированный сбор открытых научных публикаций по RAG, Query Rewriting, Query Expansion, медицинскому NLP и клиническому поиску. Результаты используются для обзора научных аналогов и формирования исследовательского контекста магистерской работы.</p>
<p><b>Источники:</b> PubMed, arXiv, Crossref. <b>Технологии:</b> Python, requests, BeautifulSoup, SQLite, pandas, matplotlib.</p></section>
<section><h2>2. Итоговая статистика</h2><div class="cards">
<div class="card"><div class="num">{stats['total']}</div>Публикаций в базе</div>
<div class="card"><div class="num">{stats['filtering']['raw']}</div>Собрано записей</div>
<div class="card"><div class="num">{stats['filtering']['duplicates']}</div>Удалено дубликатов</div>
<div class="card"><div class="num">{stats['filtering']['noise']}</div>Удалено шума</div>
</div></section>
<section><h2>3. Результаты фильтрации</h2>
<p>Пропуски: {stats['filtering']['missing']}; дубликаты: {stats['filtering']['duplicates']}; шум: {stats['filtering']['noise']}; сохранено: {stats['filtering']['kept']}.</p>
<div class="scroll"><table><thead><tr><th>Название</th><th>Причина удаления</th></tr></thead><tbody>{detail_rows}</tbody></table></div></section>
<section><h2>4. Аналитика</h2>{chart_imgs}
<h3>Тематические категории (автоматическая предварительная группировка)</h3><pre>{escape(json.dumps(stats['categories'], ensure_ascii=False, indent=2))}</pre>
<p><small>Автоматическая классификация по ключевым словам является предварительной и требует экспертной проверки.</small></p></section>
<section><h2>5. Собранные публикации</h2>
<p>Полный текст извлекается только при наличии открытого HTML/XML-представления. Если он недоступен, запись сохраняется с аннотацией и явным указанием отсутствия полного текста.</p>
<div class="scroll"><table><thead><tr><th>Заголовок</th><th>Автор</th><th>Аннотация</th><th>Источник</th><th>Год</th><th>Длина текста</th><th>Полный текст</th><th>Ссылка</th></tr></thead>
<tbody>{table_rows()}</tbody></table></div></section>
<section><h2>6. Ограничения</h2><p>Результаты зависят от поисковых запросов, доступности API и открытых полных текстов. Наличие публикации в каталоге не является подтверждением клинической эффективности метода. Отбор и содержательная оценка должны выполняться исследователем.</p></section>
<footer><small>Сформировано локальной программой Medical RAG Lab 6.</small></footer>
</main></body></html>"""

    path = OUTPUT_DIR / "index.html"
    path.write_text(html, encoding="utf-8")
    return path
