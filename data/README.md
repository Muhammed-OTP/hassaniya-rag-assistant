# Corpus

`corpus.xlsx` holds the questions and answers of the project.

Sheet `Questions`: `question_id`, `answer_id`, `topic`, `language`, `question`, `origin`

Sheet `Answers`: `answer_id`, `topic`, `situation`, `answer`, `answer_fr`, `checked`

- Several questions can share one `answer_id`: they are different ways to ask the same thing.
- `origin` is `real` (a message written by a driver) or `constructed` (written for the project in French and Arabic).
- `checked` says if the answer was confirmed by the support team.

**Privacy:** the messages contain no names and no personal phone numbers. The only numbers are the public numbers of the service. The company allowed this use for academic work.
