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

The corpus has 243 questions and 49 situations. Several questions can share the same situation, because people ask the same thing in different ways. It joins two parts:

| Origin | Hassaniya | Arabic | French | Mixed | Total |
|---|---|---|---|---|---|
| Real: written messages of drivers to a support team | 107 | 28 | 5 | 3 | **143** |
| Constructed: written for the project, customers and drivers | 0 | 50 | 50 | 0 | **100** |

The two parts answer different questions, so they are always measured separately. The real part shows how people write. It is not balanced: there are too few French and mixed questions to draw a conclusion for them. The constructed part has two different questions per topic, each in French and in Arabic.

20 of the 49 situations have no written answer yet. For these, the assistant sends the user to a human agent.

Hassaniya has no single standard spelling, so the same word can be written in several ways. The questions are kept as people really write them, because this variation is part of the problem.

**Privacy:** the corpus contains no names, no personal phone numbers and no addresses. The company allowed its use for academic work.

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

### Results

Two real questions are alone in their situation and cannot be tested this way.

| Method | Questions | Recall@1 | Recall@3 | MRR |
|---|---|---|---|---|
| BM25 on words | 141 real | 0.35 | 0.50 | 0.44 |
| BM25 on letters | 141 real | 0.48 | 0.62 | 0.58 |
| Embeddings | 141 real | 0.46 | 0.62 | 0.58 |
| **Hybrid** | 141 real | **0.50** | **0.71** | **0.62** |
| BM25 on words | 100 constructed | 0.05 | 0.18 | 0.16 |
| BM25 on letters | 100 constructed | 0.14 | 0.28 | 0.26 |
| **Embeddings** | 100 constructed | **0.65** | **0.84** | **0.76** |
| Hybrid | 100 constructed | 0.16 | 0.33 | 0.31 |

**What the numbers show**

- On real messages, the hybrid method is the best. Letters and embeddings have close scores but make different errors.
- Embeddings are weaker when the language has fewer resources. On the same 50 constructed questions, Recall@1 is 0.82 in French and 0.48 in Arabic. On the 105 real Hassaniya questions it is 0.39, and there the letter method is better (0.50).
- The hybrid method is not always better: when one of the two methods is very weak, it pulls the other one down.

For the constructed questions, the translation of the question stays in the index. Embeddings can find it, letters cannot, because the alphabets are different. The scores by language are in `results/scores.csv`.

## How to run

```
pip install -r requirements.txt
python -m src.evaluate --methods bm25_words bm25_letters
python -m src.rag "شنهي طريقة الشحن"
python app.py
```

The assistant uses an open model through the Groq API: set the key in the environment variable `GROQ_API_KEY`. Without a key, it shows the stored answer of the closest situation. The embeddings need a larger download, so `run_on_colab.ipynb` runs them on Google Colab.

| File | Role |
|---|---|
| `src/corpus.py` | Loads the corpus and normalises the text |
| `src/search.py` | The four search methods |
| `src/evaluate.py` | Leave-one-out evaluation |
| `src/rag.py` | Search, then answer with the language model |
| `app.py` | Demo page |
| `data/` | The corpus and its format |
| `tp/` | TP0: Transformers with Hugging Face, notebook and report |
| `cours/` | Course on LLMs for low-resource languages, built from this project |

## Status

The project is in progress. The search, the evaluation and a first demo work. The demo uses the letter method, because it runs on any computer. The corpus still needs customer questions in Hassaniya and the 20 missing answers.

## Limits

- The corpus is small, so the results will not represent all Hassaniya speakers or regions.
- The customer questions are constructed, not collected, and none of them is in Hassaniya yet.
- The questions cover one domain only, and the situation and language labels still need a full check.
- Leave-one-out measures the search only, not the quality of the final reply.
- The Hassaniya text will be checked by one native speaker only.

## Related work

- HASSANIYA sentiment dataset, M. E. M. El Arby, Mendeley Data.
- AI-for-RIM, Arabic-Hassaniya sentence pairs, Hugging Face.
- Enemray, a language model for Hassaniya, arXiv 2609.14829.
- Study on RAG with questions in Moroccan Darija, preprints.org 202610.2180.
