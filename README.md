# Medical RAG Lab 6

Лабораторная работа по сбору и анализу научных публикаций по теме:
«Исследование влияния методов переформулировки запроса на клиническую релевантность ответа в русскоязычной медицинской RAG-системе».

## Источники
- PubMed — NCBI E-utilities API
- arXiv — Atom API и HTML-представление ar5iv
- Crossref — REST API метаданных
## Технологии

- Python 3.12
- Requests
- BeautifulSoup4
- SQLite
- Pandas
- Matplotlib

## Запуск (Windows PowerShell)
```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python main.py
```

Результаты:
- `data/articles.db` — SQLite
- `charts/` — графики
- `output/index.html` — итоговая веб-страница

Если PowerShell запрещает активацию окружения, выполните:
`Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`

## Важные ограничения
Полный текст доступен не для каждой публикации. PubMed и Crossref в основном предоставляют метаданные/аннотации; Europe PMC может предоставить открытый полный текст по PMCID; arXiv — HTML-представление, если оно доступно. Пустое поле полного текста не заменяется аннотацией.

Ключевые слова используются для предварительной фильтрации, а не для окончательной экспертной оценки научной или клинической релевантности.
