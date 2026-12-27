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

The corpus is built for this project. The target is about 40 support answers and 100 questions, with each question written in four forms: Hassaniya, Arabic, French and mixed.

| Field | Meaning |
|---|---|
| `question_id` | Number of the question |
| `answer_id` | Number of the correct answer in the knowledge base |
| `language` | `hassaniya`, `arabic`, `french` or `mixed` |
| `question` | Text of the question |
| `topic` | Ride, price, driver registration, account, complaint |

Hassaniya has no single standard spelling, so the same word can be written in several ways. The questions are kept as people really say them, because this variation is part of the problem.

**Privacy:** the corpus must not contain names, phone numbers or any other personal information. The data is used for academic work only.

## Evaluation

Three search methods will be compared on the same questions:

| Method | Idea |
|---|---|
| BM25 | Matches the words of the question with the words of the document |
| Multilingual embeddings | Compares the meaning, even when the words are different |
| Hybrid | Combines both scores |

The measures are:

- **Recall@1 and Recall@3:** how often the correct answer is in first place, or in the first three.
- **MRR:** how high the correct answer is ranked on average.

The results will be reported separately for each language, to see how much quality is lost between Arabic or French and Hassaniya.

## Status

The project is in progress. The topic, the corpus format and the evaluation method are defined. The corpus is being collected. There are no results yet.

## Limits

- The corpus is small, so the results will not represent all Hassaniya speakers or regions.
- The questions cover one domain only.
- The Hassaniya text is checked by one native speaker.

## Related work

- HASSANIYA sentiment dataset, M. E. M. El Arby, Mendeley Data.
- AI-for-RIM, Arabic-Hassaniya sentence pairs, Hugging Face.
- Enemray, a language model for Hassaniya, arXiv 2609.14829.
- Study on RAG with questions in Moroccan Darija, preprints.org 202610.2180.
