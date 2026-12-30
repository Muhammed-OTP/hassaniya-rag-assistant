"""Step 1: load the corpus and normalise the text."""
import re
from collections import namedtuple

from openpyxl import load_workbook

Question = namedtuple("Question", "id answer_id topic language text origin")
Answer = namedtuple("Answer", "id topic situation text")

# Letters that people write in different ways for the same sound
SAME_LETTERS = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ى": "ي", "ة": "ه",
                              "ؤ": "و", "ئ": "ي", "گ": "ك", "ڤ": "ف"})


def normalise(text):
    text = text.lower().translate(SAME_LETTERS)
    text = re.sub("[\u064b-\u0652\u0640]", "", text)   # vowel marks and stretching
    text = re.sub(r"[^\w\s]", " ", text)
    return " ".join(text.split())


def _rows(sheet):
    rows = sheet.iter_rows(values_only=True)
    header = next(rows)
    for row in rows:
        if row[0]:
            yield {name: ("" if value is None else str(value).strip())
                   for name, value in zip(header, row)}


def load_corpus(path="data/corpus.xlsx"):
    book = load_workbook(path, read_only=True)
    questions = [Question(r["question_id"], r["answer_id"], r["topic"], r["language"], r["question"],
                          r.get("origin") or "real")
                 for r in _rows(book["Questions"])]
    answers = {r["answer_id"]: Answer(r["answer_id"], r["topic"], r["situation"], r["answer"])
               for r in _rows(book["Answers"])}
    unknown = {q.answer_id for q in questions} - set(answers)
    if unknown:
        raise ValueError(f"Questions point to missing answers: {sorted(unknown)}")
    return questions, answers
