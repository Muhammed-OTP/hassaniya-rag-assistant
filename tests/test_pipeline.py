from types import SimpleNamespace

import pytest
from openpyxl import Workbook

from src.corpus import normalise
from src.evaluate import evaluate, summary
from src.corpus import load_corpus
from src.rag import HUMAN, Assistant
from src.search import METHODS


@pytest.fixture
def corpus(tmp_path):
    book = Workbook()
    q = book.active
    q.title = "Questions"
    q.append(["question_id", "answer_id", "topic", "language", "question"])
    for row in [("Q1", "A", "recharge", "arabic", "كيفية شحن الرصيد"),
                ("Q2", "A", "recharge", "hassaniya", "طريقة الشحن"),
                ("Q3", "B", "company", "arabic", "أين مقر الشركة"),
                ("Q4", "B", "company", "hassaniya", "مقركم في امنين")]:
        q.append(row)
    a = book.create_sheet("Answers")
    a.append(["answer_id", "topic", "situation", "answer"])
    a.append(["A", "recharge", "Recharge", "الشحن من داخل التطبيق"])
    a.append(["B", "company", "Office", None])
    path = tmp_path / "corpus.xlsx"
    book.save(path)
    return path


def fake_client(reply):
    create = lambda **kwargs: SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content=reply))])
    return SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))


def test_two_spellings_become_the_same():
    assert normalise("أَلْشحنة") == normalise("الشحنه")


def test_reply_uses_the_model_when_an_answer_exists(corpus):
    text, found = Assistant(corpus, client=fake_client("<think>x</think>من التطبيق")).reply("شحن الرصيد")
    assert text == "من التطبيق" and found[0][0].id == "A"


def test_missing_answer_goes_to_a_human(corpus):
    text, found = Assistant(corpus, client=fake_client("invented")).reply("مقر الشركة")
    assert text == HUMAN and found[0][0].id == "B"


def test_unknown_question_goes_to_a_human(corpus):
    assert Assistant(corpus, client=fake_client("invented")).reply("zzz")[0] == HUMAN


def test_without_a_key_the_stored_answer_is_shown(corpus, monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    assert Assistant(corpus).reply("شحن الرصيد")[0] == "الشحن من داخل التطبيق"


def test_evaluation_counts_every_question(corpus):
    questions, _ = load_corpus(corpus)
    result = summary(evaluate(questions, METHODS["bm25_letters"]))
    assert result["questions"] == 4 and 0 <= result["recall@1"] <= result["recall@3"] <= 1
