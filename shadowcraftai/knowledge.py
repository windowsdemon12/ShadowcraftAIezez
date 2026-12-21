"""Retrieval-based answer engine for ShadowcraftAI 0.9.

Curated retrieval QA with multiple knowledge packs. This is not a generative LLM:
the system retrieves the closest supported answer and should admit uncertainty.
"""
from __future__ import annotations

import re
import unicodedata
from difflib import SequenceMatcher
from pathlib import Path

DATA_DIR = Path("data")
CORPUS_PATH = DATA_DIR / "tiny_corpus.txt"
STOP = {
    "a", "aby", "ale", "bo", "czy", "do", "dla", "i", "jak", "jaka", "jaki",
    "jakie", "jest", "jestem", "mi", "na", "nad", "nie", "o", "od", "oraz",
    "po", "pod", "się", "to", "w", "we", "z", "za", "że", "co", "kim",
    "mam", "masz", "ma", "mój", "moja", "moje", "twoj", "twoja", "ten",
    "ta", "te", "proszę", "powiedz", "wyjaśnij", "opowiedz", "możesz",
}
EXTRA_QA = [
    ("Jakim modelem AI jesteś?", "Jestem ShadowcraftAI — eksperymentalnym projektem AI rozwijanym od podstaw. W wersji 0.9 rozmowa korzysta z bazy wiedzy i dopasowania pytań. Mały Transformer jest osobnym eksperymentem i nie jest jeszcze silnikiem rozmowy."),
    ("Kim jesteś?", "Jestem ShadowcraftAI, eksperymentalnym asystentem rozwijanym w ramach własnego projektu. Korzystam z bazy wiedzy, pamięci bieżącej sesji i API wspólnego dla różnych urządzeń."),
    ("Cześć", "Cześć! Jestem ShadowcraftAI. Mogę pomóc w podstawowych tematach technologii, komputerów, programowania, nauki i działania AI."),
    ("Hej", "Hej! Co chcesz wiedzieć?"),
    ("Czy jesteś inteligentny?", "Jeszcze nie w takim sensie jak zaawansowane modele językowe. Obecnie wyszukuję odpowiedzi w bazie wiedzy i korzystam z ograniczonego kontekstu rozmowy. Nie mam jeszcze ogólnego rozumowania."),
    ("Co potrafisz?", "Potrafię odpowiadać na pytania z bazy wiedzy, zapamiętywać historię bieżącej sesji i udostępniać wspólny interfejs API dla aplikacji, takich jak bot Discord i okulary AR."),
    ("Jak działa ShadowcraftAI?", "ShadowcraftAI 0.9 ma silnik wyszukiwania odpowiedzi, rozszerzalną bazę wiedzy, pamięć historii sesji i API HTTP. Transformer trenowany od zera pozostaje oddzielnym eksperymentem."),
    ("Dlaczego nie znasz odpowiedzi?", "Moja baza wiedzy jest ograniczona. Jeśli nie znajduję wystarczająco dobrego dopasowania, wolę przyznać, że nie wiem, niż zgadywać."),
    ("Dziękuję", "Nie ma za co!"),
    ("Dzięki", "Nie ma za co!"),
]


def _normalize(text: str) -> str:
    text = unicodedata.normalize("NFKC", text.lower())
    return " ".join(re.findall(r"[a-ząćęłńóśźż0-9]+", text))


def _stem(word: str) -> str:
    for suffix in ("owego", "owej", "owym", "ami", "ach", "owie", "enie",
                   "aniu", "eniu", "iem", "om", "em", "ze", "ie", "ów",
                   "ą", "ę", "a", "u", "y", "e", "i"):
        if len(word) > len(suffix) + 3 and word.endswith(suffix):
            return word[:-len(suffix)]
    return word


def _terms(text: str) -> set[str]:
    return {_stem(w) for w in _normalize(text).split() if w not in STOP and len(w) > 1}


def _char_ngrams(text: str) -> set[str]:
    compact = _normalize(text).replace(" ", "")
    if len(compact) < 3:
        return {compact} if compact else set()
    return {compact[i:i + 3] for i in range(len(compact) - 2)}


def _read_qa_file(path: Path):
    if not path.exists():
        return []
    text = path.read_text(encoding="utf-8")
    pattern = r"### Użytkownik:\s*(.*?)\s*### ShadowcraftAI:\s*(.*?)(?=\n### Użytkownik:|\Z)"
    pairs = []
    for question, answer in re.findall(pattern, text, flags=re.S):
        question, answer = question.strip(), answer.strip()
        if question and answer:
            pairs.append((question, answer))
    return pairs


def _load_pairs():
    pairs = list(EXTRA_QA)

    # Load the original corpus and every numbered knowledge pack.
    paths = [CORPUS_PATH]
    paths.extend(sorted(DATA_DIR.glob("knowledge_pack_*.txt")))
    for path in paths:
        pairs.extend(_read_qa_file(path))

    # Dynamically include examples added from the panel or API.
    try:
        from .storage import get_knowledge
        pairs.extend(get_knowledge())
    except Exception:
        pass

    # Keep the first answer for duplicate normalized questions.
    unique = {}
    for question, answer in pairs:
        unique.setdefault(_normalize(question), (question, answer))
    return list(unique.values())


def answer_question(question: str) -> tuple[str, float, str]:
    question = question.strip()
    if not question:
        return ("Napisz pytanie, a spróbuję znaleźć odpowiedź.", 1.0, "system")

    pairs = _load_pairs()
    qnorm = _normalize(question)
    qterms = _terms(question)
    qgrams = _char_ngrams(question)
    best = None
    second = 0.0

    for known_question, answer in pairs:
        knorm = _normalize(known_question)
        if qnorm == knorm:
            return answer, 1.0, known_question
        kterms = _terms(known_question)
        if not qterms or not kterms:
            continue
        overlap = qterms & kterms
        coverage = len(overlap) / len(qterms)
        union = qterms | kterms
        jaccard = len(overlap) / len(union) if union else 0.0
        kgrams = _char_ngrams(known_question)
        gram_score = len(qgrams & kgrams) / len(qgrams | kgrams) if qgrams and kgrams else 0.0
        sequence = SequenceMatcher(None, qnorm, knorm).ratio()
        score = 0.58 * coverage + 0.22 * jaccard + 0.12 * gram_score + 0.08 * sequence
        if best is None or score > best[0]:
            if best is not None:
                second = best[0]
            best = (score, answer, known_question)
        elif score > second:
            second = score

    if best and best[0] >= 0.38 and (best[0] - second >= 0.04 or best[0] >= 0.76):
        return best[1], best[0], best[2]

    return (
        "Nie mam jeszcze wystarczająco pewnej odpowiedzi. Możesz dodać ten temat do mojej bazy wiedzy w panelu albo zadać pytanie inaczej.",
        best[0] if best else 0.0,
        "brak pewnego dopasowania",
    )
