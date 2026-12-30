"""Step 4: find the best answers, then let the language model write the reply.

    python -m src.rag "شنهي طريقة الشحن"
"""
import os
import re
import sys

from .corpus import load_corpus
from .search import METHODS, rank_answers

HUMAN = "ما عندي جواب أكيد على هذا السؤال. سأحولك إلى موظف من الفريق."

RULES = """You are the assistant of a ride-hailing call center in Mauritania.
Use only the information in the passages. Do not add a price, a number, a document or a rule that is not there.
Reply in the language of the question. For Hassaniya, keep the words of the passages.
Write one to three short sentences.
If the passages do not answer the question, reply only: NO_ANSWER"""


class Assistant:
    def __init__(self, corpus="data/corpus.xlsx", method="bm25_letters", client=None):
        questions, self.answers = load_corpus(corpus)
        texts = [(q.answer_id, q.text) for q in questions]
        texts += [(a.id, a.text) for a in self.answers.values() if a.text]
        self.ids = [answer_id for answer_id, _ in texts]
        self.search = METHODS[method]().fit([text for _, text in texts])
        self.client = client

    def retrieve(self, question, k=3):
        ranking = rank_answers(self.search.scores(question), self.ids)
        return [(self.answers[i], float(s)) for i, s in ranking[:k] if s > 0]

    def reply(self, question):
        found = self.retrieve(question)
        # The closest situation has no written answer yet: do not guess
        if not found or not found[0][0].text:
            return HUMAN, found
        # Without an API key the assistant still works: it shows the stored answer
        if self.client is None and not os.environ.get("GROQ_API_KEY"):
            return found[0][0].text, found
        passages = "\n\n".join(f"[{a.id}] {a.text}" for a, _ in found if a.text)
        text = self._generate(f"Passages:\n{passages}\n\nQuestion: {question}")
        return (HUMAN if not text or "NO_ANSWER" in text else text), found

    def _generate(self, prompt):
        if self.client is None:
            from groq import Groq
            self.client = Groq()   # reads GROQ_API_KEY
        answer = self.client.chat.completions.create(
            model=os.environ.get("GROQ_MODEL", "qwen/qwen3.8-27b"),
            messages=[{"role": "system", "content": RULES}, {"role": "user", "content": prompt}],
            temperature=0.2,
        ).choices[0].message.content or ""
        return re.sub(r"<think>.*?</think>", "", answer, flags=re.S).strip()


if __name__ == "__main__":
    text, found = Assistant().reply(" ".join(sys.argv[1:]))
    print(text)
    for a, score in found:
        print(f"  {a.id}  {a.situation}  ({score:.2f})")
