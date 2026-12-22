"""The web page. Start it with: streamlit run app.py"""
import json
import streamlit as st

from answer import answer
from graph import all_facts, connect, save, search, sources
from reader import find_facts, get_llm, read_pdf

st.title("Knowledge Graph Builder")
st.write("Add a PDF, turn it into a graph of facts, then ask questions about it.")


@st.cache_resource
def start():
    return connect(), get_llm()


driver, llm = start()

pdf = st.file_uploader("Choose a PDF", type="pdf")
if pdf and st.button("Build the graph"):
    pages = read_pdf(pdf)
    if not pages:
        st.error("No text found. This PDF may be a scan.")
    else:
        bar, count = st.progress(0.0), 0
        for done, (number, text) in enumerate(pages, start=1):
            facts = find_facts(text, llm)
            save(driver, facts, pdf.name, number)
            count += len(facts)
            bar.progress(done / len(pages))
        st.success(f"Saved {count} facts from {len(pages)} pages.")

source = st.selectbox("Search and graph scope", [None, *sources(driver)],
                      format_func=lambda name: name or "All documents")
question = st.text_input("Ask a question")
if question:
    facts = search(driver, question, source)
    st.write(answer(question, facts, llm))
    if facts:
        with st.expander("Facts and sources"):
            for i, f in enumerate(facts, 1):
                st.write(f"[{i}] {f['subject']} {f['relation']} {f['object']} "
                         f"({f['file']}, page {f['page']})")

if st.button("Prepare facts for the browser explorer"):
    records, _, _ = driver.execute_query("""
        MATCH (a:Entity)-[r:FACT]->(b:Entity)
        WHERE $file IS NULL OR r.file=$file
        RETURN a.name AS subject, r.relation AS relation, b.name AS object,
               r.file AS file, r.page AS page ORDER BY file, page, subject
    """, file=source)
    st.download_button("Download facts JSON", json.dumps([dict(row) for row in records]),
                       "facts.json", "application/json")

if st.checkbox("Show the graph"):
    edges = []
    for f in all_facts(driver, source):
        names = [f[key].replace("\\", "").replace('"', "'") for key in ("subject", "object", "relation")]
        edges.append('"{}" -> "{}" [label="{}"]'.format(*names))
    st.graphviz_chart("digraph { rankdir=LR; " + "; ".join(edges) + " }")
