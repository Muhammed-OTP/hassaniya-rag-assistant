"""Demo page: python app.py"""
import gradio as gr

from src.rag import Assistant

assistant = Assistant()


def ask(question):
    if not question.strip():
        return "", []
    text, found = assistant.reply(question)
    return text, [[a.id, a.situation, round(score, 2)] for a, score in found]


gr.Interface(
    fn=ask,
    inputs=gr.Textbox(label="Question (Hassaniya, Arabic, French)", rtl=True),
    outputs=[gr.Textbox(label="Reply", rtl=True),
             gr.Dataframe(headers=["answer", "situation", "score"], label="What the search found")],
    title="Multilingual RAG assistant for a call center",
    flagging_mode="never",
).launch()
