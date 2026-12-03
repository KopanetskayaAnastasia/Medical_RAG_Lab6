from dataclasses import dataclass, asdict
import re

@dataclass
class Article:
    title: str
    author: str
    abstract: str
    full_text: str
    url: str
    source: str
    doi: str = ""
    publication_year: int | None = None
    full_text_available: bool = False

    @property
    def text_length(self) -> int:
        return len(self.full_text or "")

    def to_dict(self):
        return asdict(self)

def clean_text(value) -> str:
    if value is None:
        return ""
    value = re.sub(r"<[^>]+>", " ", str(value))
    return " ".join(value.split())
