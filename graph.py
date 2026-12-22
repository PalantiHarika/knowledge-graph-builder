"""Saves facts in Neo4j and finds them again."""
import os
import re

SAVE = """
MERGE (a:Entity {name: $subject})
MERGE (b:Entity {name: $object})
MERGE (a)-[:FACT {relation: $relation, file: $file, page: $page}]->(b)
"""

SEARCH = """
MATCH (a:Entity)-[r:FACT]->(b:Entity)
WHERE $source IS NULL OR r.file = $source
WITH a, r, b, [w IN $words WHERE toLower(a.name + ' ' + r.relation + ' ' + b.name) CONTAINS w] AS hits
WHERE size(hits) > 0
RETURN a.name AS subject, r.relation AS relation, b.name AS object, r.file AS file, r.page AS page
ORDER BY size(hits) DESC, file, page, subject, relation, object LIMIT 25
"""

ALL = """
MATCH (a:Entity)-[r:FACT]->(b:Entity)
WHERE $source IS NULL OR r.file = $source
RETURN a.name AS subject, r.relation AS relation, b.name AS object LIMIT 100
"""

COMMON = set("a an and are by did do does for from how in is it of on or the to was were "
             "what when where which who whom why with".split())


def connect():
    from neo4j import GraphDatabase
    return GraphDatabase.driver(
        os.getenv("NEO4J_URI", "neo4j://localhost:7687"),
        auth=(os.getenv("NEO4J_USER", "neo4j"), os.environ["NEO4J_PASSWORD"]))


def save(driver, facts, file, page):
    for subject, relation, obj in facts:
        driver.execute_query(SAVE, subject=subject, relation=relation, object=obj,
                             file=file, page=page)


def keywords(question):
    words = re.findall(r"\w+", question.lower())
    return list(dict.fromkeys(w for w in words if w not in COMMON and len(w) > 1))


def sources(driver):
    records, _, _ = driver.execute_query(
        "MATCH ()-[r:FACT]->() WHERE r.file IS NOT NULL RETURN DISTINCT r.file AS file ORDER BY file")
    return [row["file"] for row in records]


def search(driver, question, source=None):
    words = keywords(question)
    if not words:
        return []
    records, _, _ = driver.execute_query(SEARCH, words=words, source=source)
    return [dict(record) for record in records]


def all_facts(driver, source=None):
    records, _, _ = driver.execute_query(ALL, source=source)
    return [dict(record) for record in records]
