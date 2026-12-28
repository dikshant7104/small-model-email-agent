import json

from agent import run_agent
from grader import grade

with open("data/inboxes.json") as file:
    inboxes = json.load(file)
with open("data/answers.json") as file:
    answers = json.load(file)


def pretend_model(history):
    script = [
        {"tool": "search_email", "input": "interview"},
        {"tool": "read_email", "input": 1},
        {"answer": [{"company": "Northwind", "type": "interview", "date": "2026-12-14"}]},
    ]
    return script[len(history)]


answer, history = run_agent(pretend_model, inboxes["inbox_1"])

for step in history:
    print(step)
print("Answer:", answer)
print("Grade:", grade(answer, answers["inbox_1"]))