"""Tiny BM25 retriever over data/banking_faq.txt. No vector database is needed for 7 sections."""
import math
import os
import re
from collections import Counter

FAQ_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "banking_faq.txt")
STOPWORDS = {"the", "a", "an", "is", "are", "my", "i", "to", "of", "and", "or", "in", "it", "do", "what",
             "how", "can", "you", "me", "for", "on", "hai", "kya", "ka", "ki", "ko", "mera", "है", "क्या",
             "का", "की", "को", "में", "मेरा"}


def _tokens(text: str) -> list[str]:
    # \w alone splits Devanagari words at vowel signs, so include the whole block.
    return [t for t in re.findall(r"[a-z0-9]+|[\u0900-\u0963]+", text.lower()) if t not in STOPWORDS]


class KnowledgeBase:
    def __init__(self, path: str = FAQ_PATH):
        with open(path, encoding="utf-8") as f:
            raw = f.read()
        self.sections = []
        for block in re.split(r"^## ", raw, flags=re.M)[1:]:
            title, body = block.split("\n", 1)
            answer = "\n".join(l for l in body.splitlines() if not l.startswith("Keywords:")).strip()
            self.sections.append({"title": title.strip(), "text": answer, "tokens": Counter(_tokens(block))})
        self.avg_len = sum(sum(s["tokens"].values()) for s in self.sections) / len(self.sections)

    def search(self, query: str, top_k: int = 3) -> list[dict]:
        terms, n = set(_tokens(query)), len(self.sections)
        scored = []
        for section in self.sections:
            length, score = sum(section["tokens"].values()), 0.0
            for term in terms:
                tf = section["tokens"][term]
                if tf:
                    df = sum(1 for s in self.sections if s["tokens"][term])
                    idf = math.log(1 + (n - df + 0.5) / (df + 0.5))
                    score += idf * tf * 2.5 / (tf + 1.5 * (0.25 + 0.75 * length / self.avg_len))
            if score > 0:
                scored.append((score, section))
        scored.sort(key=lambda item: item[0], reverse=True)
        return [s for _, s in scored[:top_k]]
