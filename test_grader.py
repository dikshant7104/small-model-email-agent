# Checks that the data and the grader behave as expected.
import json
from datetime import date

from grader import grade

KEY = [{"company": "Northwind", "type": "interview", "date": "2026-12-14"}]


def load(path):
    with open(path) as file:
        return json.load(file)


def test_correct_answer_passes():
    assert grade(KEY, KEY)["passed"]


def test_capital_letters_do_not_matter():
    answer = [{"company": "NORTHWIND", "type": "Interview", "date": "2026-12-14"}]
    assert grade(answer, KEY)["passed"]


def test_wrong_date_fails():
    answer = [{"company": "Northwind", "type": "interview", "date": "next Monday"}]
    assert not grade(answer, KEY)["passed"]


def test_missing_item_fails():
    assert not grade([], KEY)["passed"]


def test_extra_item_fails():
    extra = {"company": "Shoes", "type": "interview", "date": "2026-12-07"}
    assert not grade(KEY + [extra], KEY)["passed"]


def test_repeated_item_fails():
    assert not grade(KEY + KEY, KEY)["passed"]


def test_empty_inbox_with_empty_answer_passes():
    assert grade([], [])["passed"]


def test_every_inbox_has_an_answer_with_real_dates():
    inboxes = load("data/inboxes.json")
    answers = load("data/answers.json")
    assert inboxes.keys() == answers.keys()
    for items in answers.values():
        for item in items:
            date.fromisoformat(item["date"])
def test_wrong_answer_is_false():
    assert grade([], KEY)["passed"] is False