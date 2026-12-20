"""Reads a PDF and asks an LLM to list the facts in it."""
import json
import os
import re

from pypdf import PdfReader

PROMPT = """List the clear facts in the text below.
Reply with a JSON list only. Each fact looks like this:
{{"subject": "Marie Curie", "relation": "discovered", "object": "radium"}}
Use short names. Only use what the text says. If there are no facts, reply [].

Text:
{text}"""


def get_llm():
    from langchain.chat_models import init_chat_model
    # Ollama runs on your own laptop, so it needs no API key.
    return init_chat_model(os.getenv("LLM_MODEL", "ollama:llama3.1"), temperature=0)


def read_pdf(file):
    """Return (page number, text) for every page that has text."""
    pages = []
    for number, page in enumerate(PdfReader(file).pages, start=1):
        text = (page.extract_text() or "").strip()
        if text:
            pages.append((number, text))
    return pages


def split(text):
    from langchain_text_splitters import RecursiveCharacterTextSplitter
    return RecursiveCharacterTextSplitter(chunk_size=1500, chunk_overlap=150).split_text(text)


def parse_facts(reply):
    """LLMs sometimes add extra words, so keep only the JSON list."""
    found = re.search(r"\[.*\]", reply, re.DOTALL)
    if not found:
        return []
    try:
        items = json.loads(found.group())
    except json.JSONDecodeError:
        return []
    facts = []
    for item in items:
        if not isinstance(item, dict):
            continue
        fact = [str(item.get(key) or "").strip() for key in ("subject", "relation", "object")]
        if all(fact):
            facts.append(tuple(fact))
    return facts


def find_facts(text, llm):
    facts = []
    for chunk in split(text):
        reply = llm.invoke(PROMPT.format(text=chunk)).content
        facts.extend(parse_facts(reply))
    return list(dict.fromkeys(facts))      # remove repeats, keep the order
