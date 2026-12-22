"""Answers a question using only facts from the graph. This is the RAG step."""

import re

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
    reply = llm.invoke(PROMPT.format(facts="\n".join(lines), question=question)).content
    if not isinstance(reply, str):
        return "I can't find that in your documents."
    citations = re.findall(r"\[([0-9]+)\]", reply)
    if not citations or any(len(n) > 3 or not 1 <= int(n) <= len(facts) for n in citations):
        return "I can't find that in your documents."
    return reply
