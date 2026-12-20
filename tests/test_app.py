from answer import answer
from graph import keywords
from reader import parse_facts


class FakeLLM:
    """Stands in for the real model so tests run without one."""
    def invoke(self, prompt):
        self.prompt = prompt
        return type("Reply", (), {"content": "Radium [1]"})


def test_finds_json_inside_extra_words():
    reply = 'Here you go:\n[{"subject": "Curie", "relation": "discovered", "object": "radium"}] Done!'
    assert parse_facts(reply) == [("Curie", "discovered", "radium")]


def test_ignores_bad_replies():
    assert parse_facts("no facts here") == []
    assert parse_facts("[{broken]") == []
    assert parse_facts('[{"subject": "Curie"}, "text"]') == []


def test_keywords_drop_common_words():
    assert keywords("What did Curie discover?") == ["curie", "discover"]


def test_answer_gives_numbered_facts_to_the_llm():
    llm = FakeLLM()
    facts = [{"subject": "Curie", "relation": "discovered", "object": "radium"}]
    assert answer("What did Curie discover?", facts, llm) == "Radium [1]"
    assert "[1] Curie discovered radium" in llm.prompt


def test_no_facts_means_no_guess():
    assert "can't find" in answer("Who?", [], None)
