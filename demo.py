"""Shows the grader working on inbox_2, using made-up agent answers."""
import json

from grader import grade

with open("data/answers.json") as file:
    answers = json.load(file)

good_answer = [
    {"company": "BluePeak", "type": "assessment", "date": "2026-12-11"},
    {"company": "GreenLeaf", "type": "interview", "date": "2026-12-16"},
]
bad_answer = [
    {"company": "BluePeak", "type": "assessment", "date": "this Friday"},
    {"company": "GreenLeaf", "type": "interview", "date": "2026-12-16"},
]

print("Good answer:", grade(good_answer, answers["inbox_2"]))
print("Bad answer: ", grade(bad_answer, answers["inbox_2"]))
