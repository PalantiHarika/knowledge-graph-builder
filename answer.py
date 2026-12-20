"""Answers a question using only facts from the graph. This is the RAG step."""

PROMPT = """Answer the question using only these facts.
After each statement, give the number of the fact you used, like [1].
If the facts do not answer the question, say "I can't find that in your documents."

Facts:
{facts}

Question: {question}"""


def answer(question, facts, llm):
    if not facts:
        return "I can't find that in your documents."
    lines = [f"[{i}] {f['subject']} {f['relation']} {f['object']}" for i, f in enumerate(facts, 1)]
    return llm.invoke(PROMPT.format(facts="\n".join(lines), question=question)).content
