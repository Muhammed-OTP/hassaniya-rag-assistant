# Multilingual RAG Assistant for a Call Center (Hassaniya, Arabic, French)

**Assistant RAG multilingue (hassaniya, arabe, français) pour le centre d'appels**

Mohamed Salem Ebnou (C34613)
Master 2 Artificial Intelligence (NLP and Computer Vision), 2026-2027
Faculté des Sciences et Techniques, Université de Nouakchott
Module: LLMs pour Langues Nationales

## The problem

In Mauritania, a customer who calls a support service often speaks Hassaniya and mixes it with Arabic and French in the same sentence. The support documents are usually written in Arabic or French only. Most language models are trained on very little Hassaniya, so they may misunderstand the question or find the wrong information.

This project works on a call center for a ride-hailing service. The customers ask how to order a ride or how the price is calculated. The drivers ask how to register or how to solve a problem.

## Research question

Can a search system find the right support answer when the question is asked in Hassaniya, or in a mix of languages?

## Approach

The project uses RAG (Retrieval-Augmented Generation). The model does not answer from its own memory. It first searches a small knowledge base, then writes an answer from what it found.

1. The user asks a question in Hassaniya, Arabic, French or a mix.
2. The system searches the knowledge base for the closest answers.
3. The language model writes a reply using only these answers.
4. If nothing relevant is found, the system says so and sends the user to a human agent.

The main focus is step 2. If the search returns the wrong document, the final answer will also be wrong.

## Corpus

The questions come from real written messages of drivers to a support team. Each question is linked to one of 31 situations, and each situation has one answer. Several questions can share the same situation, because people ask the same thing in different ways.

| Language | Questions |
|---|---|
| Hassaniya | 107 |
| Arabic | 28 |
| French | 5 |
| Mixed | 3 |
| **Total** | **143** |

The languages are not balanced: there are too few French and mixed questions to draw a conclusion for them. Customer questions and most of the answers are still being collected.

Hassaniya has no single standard spelling, so the same word can be written in several ways. The questions are kept as people really write them, because this variation is part of the problem.

**Privacy:** the corpus must not contain names, phone numbers or any other personal information. The data is used for academic work only, and the corpus file is not in this repository.

## Evaluation

Four search methods are compared on the same questions:

| Method | Idea |
|---|---|
| BM25 on words | Matches the words of the question with the words of the index |
| BM25 on letters | Matches groups of 3 and 4 letters, to resist spelling differences |
| Multilingual embeddings | Compares the meaning, even when the words are different |
| Hybrid | Joins the rankings of BM25 on letters and embeddings |

The test is leave-one-out: each question is taken out of the index, then searched. The search is right if it finds the same situation through the other questions.

- **Recall@1 and Recall@3:** how often the correct situation is in first place, or in the first three.
- **MRR:** how high the correct situation is ranked on average.

### First results

On 141 questions (two situations have only one question and cannot be tested):

| Method | Recall@1 | Recall@3 | MRR |
|---|---|---|---|
| BM25 on words | 0.38 | 0.50 | 0.46 |
| BM25 on letters | 0.47 | 0.65 | 0.59 |

Embeddings and the hybrid method are not measured yet. The scores by language are in `results/scores.csv`.

## How to run

```
pip install -r requirements.txt
python -m src.evaluate --methods bm25_words bm25_letters
python -m src.rag "شنهي طريقة الشحن"
python app.py
```

The corpus goes in `data/corpus.xlsx` (format in `data/README.md`). The assistant uses an open model through the Groq API: set the key in the environment variable `GROQ_API_KEY`. The embeddings need a larger download, so `run_on_colab.ipynb` runs them on Google Colab.

| File | Role |
|---|---|
| `src/corpus.py` | Loads the corpus and normalises the text |
| `src/search.py` | The four search methods |
| `src/evaluate.py` | Leave-one-out evaluation |
| `src/rag.py` | Search, then answer with the language model |
| `app.py` | Demo page |

## Status

The project is in progress. The search, the evaluation and the assistant are written. The corpus still needs customer questions and answers.

## Limits

- The corpus is small, so the results will not represent all Hassaniya speakers or regions.
- The questions cover one domain only, and the first situation and language labels still need a full check.
- Leave-one-out measures the search only, not the quality of the final reply.
- The Hassaniya text will be checked by one native speaker only.

## Related work

- HASSANIYA sentiment dataset, M. E. M. El Arby, Mendeley Data.
- AI-for-RIM, Arabic-Hassaniya sentence pairs, Hugging Face.
- Enemray, a language model for Hassaniya, arXiv 2609.14829.
- Study on RAG with questions in Moroccan Darija, preprints.org 202610.2180.
