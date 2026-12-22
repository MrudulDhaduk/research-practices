# Exercise: write a class QuestionSet:

# __init__(self, path) loads the JSON file at path and stores the list on self
# count(self) returns how many questions there are
# get(self, qid) returns the question dict with that id, or None if not found

import json


class QuestionSet:
    def __init__(self, path):
        self.path = path
        with open(path) as f:
            self.questions = json.load(f)

    def count(self):
        count = 0
        for q in self.questions:
            count += 1
        return count

    def get(self, qid):
        for q in self.questions:
            if qid == q["id"]:
                return q
        return None


# ---------------- Tests ----------------
from pathlib import Path

JSON_PATH = Path(__file__).parent / "2_questions.json"


def test_init():
    qs = QuestionSet(JSON_PATH)
    assert qs.path == JSON_PATH
    assert isinstance(qs.questions, list)
    assert len(qs.questions) == 3


def test_count():
    qs = QuestionSet(JSON_PATH)
    assert qs.count() == 3


def test_get_existing_id():
    qs = QuestionSet(JSON_PATH)
    q = qs.get(1)
    assert isinstance(q, dict)
    assert q["id"] == 1
    assert q["question"] == "What is RAG?"
    assert qs.get(3)["answer"] == "Large Language Model"


def test_get_missing_id():
    qs = QuestionSet(JSON_PATH)
    assert qs.get(999) is None
    assert qs.get(0) is None


if __name__ == "__main__":
    tests = [test_init, test_count, test_get_existing_id, test_get_missing_id]
    failed = 0
    for t in tests:
        try:
            t()
            print(f"PASS  {t.__name__}")
        except Exception as e:  # noqa: BLE001
            failed += 1
            print(f"FAIL  {t.__name__}: {type(e).__name__}: {e}")
    print(f"\n{len(tests) - failed}/{len(tests)} passed")
