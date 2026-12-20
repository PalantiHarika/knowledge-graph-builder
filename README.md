# Knowledge Graph Builder with RAG

Add a PDF and it becomes a graph of connected facts. Ask a question and the answer comes only from those facts, with the page each one came from.

**Status:** first version, still being worked on.

## How it works

1. `reader.py` reads each PDF page, splits it into chunks with LangChain and asks an LLM for facts such as *Marie Curie, discovered, radium*.
2. `graph.py` saves each fact in Neo4j with its file name and page number.
3. For a question, `graph.py` finds the facts that share its words.
4. `answer.py` gives those facts to the LLM, which must answer from them or say it can't. This is RAG.

## Run it

1. Install [Ollama](https://ollama.com), then run `ollama pull llama3.1`. It's free and runs on your laptop.
2. Install [Neo4j Desktop](https://neo4j.com/download/), create a local database, set a password and start it.
3. In Command Prompt, inside this folder:

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
set NEO4J_PASSWORD=yourpassword
streamlit run app.py
```

Run the tests with `python -m pytest`.

## Next steps

- Join different names for the same thing, such as "M. Curie" and "Marie Curie"
- Follow links between facts to answer harder questions
- Compare the answers with plain vector search on a set of test questions

**Built with:** Python, LangChain, Neo4j, Ollama, Streamlit
