"""Retrieval-based answer engine for ShadowcraftAI.

The tiny character Transformer is kept as a training experiment. Until it can
produce reliable language, this module answers from verified Q&A examples
instead of presenting random character predictions as intelligence.
"""
from __future__ import annotations

import re
import unicodedata
from difflib import SequenceMatcher
from pathlib import Path

CORPUS_PATH = Path("data/tiny_corpus.txt")
STOP = {
    "a", "aby", "ale", "bo", "czy", "do", "dla", "i", "jak", "jaka", "jaki",
    "jakie", "jest", "jestem", "mi", "na", "nad", "nie", "o", "od", "oraz",
    "po", "pod", "się", "to", "w", "we", "z", "za", "że", "co", "kim",
    "mam", "masz", "ma", "mój", "moja", "moje", "twoj", "twoja", "ten",
    "ta", "te", "ten", "tenże", "proszę", "powiedz", "wyjaśnij"
}
EXTRA_QA = [
    ("Jakim modelem AI jesteś?", "Jestem ShadowcraftAI — eksperymentalnym projektem AI rozwijanym od podstaw. Mój obecny Transformer jest mały i nie potrafi jeszcze prowadzić swobodnej, inteligentnej rozmowy. W tej wersji korzystam z bazy wiedzy, żeby odpowiadać na znane pytania bez generowania przypadkowego tekstu."),
    ("Kim jesteś?", "Jestem ShadowcraftAI, eksperymentalnym asystentem rozwijanym w ramach własnego projektu. Na razie odpowiadam na podstawie ograniczonej bazy wiedzy, więc nie znam odpowiedzi na wszystko."),
    ("Cześć", "Cześć! Jestem ShadowcraftAI. Mogę pomóc w podstawowych tematach technologii, komputerów, programowania i działania AI."),
    ("Hej", "Hej! Co chcesz wiedzieć? Najlepiej pytaj o komputery, programowanie albo sztuczną inteligencję."),
    ("Czy jesteś inteligentny?", "Jeszcze nie w takim sensie jak zaawansowane modele językowe. Obecnie dopasowuję pytania do znanych przykładów i uczciwie informuję, kiedy nie mam wystarczającej wiedzy."),
    ("Co potrafisz?", "Na tym etapie potrafię odpowiadać na część pytań z ograniczonej bazy wiedzy, głównie o komputerach, programowaniu, sieciach i uczeniu maszynowym. Nie umiem jeszcze niezawodnie rozumować na dowolny temat."),
    ("Jak działa ShadowcraftAI?", "Projekt ma dwie części: mały Transformer trenowany od zera jako eksperyment oraz mechanizm wyszukiwania odpowiedzi w bazie wiedzy. Ponieważ Transformer nie generuje jeszcze wiarygodnego języka, rozmowa korzysta obecnie z bazy wiedzy."),
    ("Dlaczego nie znasz odpowiedzi?", "Moja baza wiedzy jest ograniczona. Jeśli nie znajduję wystarczająco dobrego dopasowania, wolę przyznać, że nie wiem, niż zgadywać."),
    ("Dziękuję", "Nie ma za co!"),
    ("Dzięki", "Nie ma za co!"),
]

def _normalize(text: str) -> str:
    text = unicodedata.normalize("NFKC", text.lower())
    return " ".join(re.findall(r"[a-ząćęłńóśźż0-9]+", text))

def _stem(word: str) -> str:
    # Lightweight Polish suffix normalization, not a full linguistic stemmer.
    for suffix in ("owego", "owej", "owym", "ami", "ach", "owie", "owego",
                   "enie", "aniu", "eniu", "iem", "om", "em", "ze", "ie",
                   "ów", "ą", "ę", "a", "u", "y", "e", "i"):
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

def _load_pairs():
    pairs = list(EXTRA_QA)
    if CORPUS_PATH.exists():
        text = CORPUS_PATH.read_text(encoding="utf-8")
        pattern = r"### Użytkownik:\s*(.*?)\s*### ShadowcraftAI:\s*(.*?)(?=\n### Użytkownik:|\Z)"
        for question, answer in re.findall(pattern, text, flags=re.S):
            question, answer = question.strip(), answer.strip()
            if question and answer:
                pairs.append((question, answer))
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
        gram_score = (len(qgrams & kgrams) / len(qgrams | kgrams)) if qgrams and kgrams else 0.0
        sequence = SequenceMatcher(None, qnorm, knorm).ratio()
        score = 0.55 * coverage + 0.20 * jaccard + 0.15 * gram_score + 0.10 * sequence
        if best is None or score > best[0]:
            if best is not None:
                second = best[0]
            best = (score, answer, known_question)
        elif score > second:
            second = score

    if best and best[0] >= 0.34 and (best[0] - second >= 0.025 or best[0] >= 0.72):
        return best[1], best[0], best[2]

    return (
        "Nie mam jeszcze wystarczającej wiedzy, żeby odpowiedzieć na to pytanie bez zgadywania. "
        "Moja obecna baza obejmuje głównie komputery, programowanie, sieci i podstawy AI.",
        best[0] if best else 0.0,
        "brak pewnego dopasowania",
    )
