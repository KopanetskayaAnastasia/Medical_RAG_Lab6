from pathlib import Path
import logging
import time
import random

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
CHARTS_DIR = BASE_DIR / "charts"
OUTPUT_DIR = BASE_DIR / "output"
DB_PATH = DATA_DIR / "articles.db"

for folder in (DATA_DIR, CHARTS_DIR, OUTPUT_DIR):
    folder.mkdir(parents=True, exist_ok=True)

USER_AGENT = "MedicalRAGResearchBot/1.0 (academic literature collection; contact: student@example.com)"
REQUEST_TIMEOUT = 35
SLEEP_MIN = 0.8
SLEEP_MAX = 1.5

# Умеренный объём для лабораторной. При необходимости увеличьте лимит.
MAX_PER_QUERY = 8

SEARCH_QUERIES = [
    "medical retrieval augmented generation",
    "clinical retrieval augmented generation",
    "query rewriting information retrieval",
    "query expansion medical information retrieval",
    "clinical natural language processing",
    "medical question answering large language models",
    "Russian medical natural language processing",
]

RELEVANCE_TERMS = [
    "retrieval augmented generation", "retrieval-augmented generation",
    "medical rag", "clinical rag", "query rewriting", "query reformulation",
    "query expansion", "query augmentation", "query decomposition",
    "information retrieval", "clinical nlp", "medical nlp",
    "medical question answering", "clinical question answering",
    "medical language model", "clinical language model",
    "медицинский rag", "медицинская rag", "переформулировка запроса",
    "переформулирование запроса", "расширение запроса",
    "медицинский nlp", "клинический поиск", "клиническая релевантность",
    "русскоязычный медицинский",
]

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger("medical_rag_lab6")

def polite_sleep():
    time.sleep(random.uniform(SLEEP_MIN, SLEEP_MAX))
