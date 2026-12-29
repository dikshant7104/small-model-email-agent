import json
import sys

from agent import run_agent
from grader import grade
from model import load_settings, make_model

MODEL =load_settings()["MODEL"]

if len(sys.argv) > 1:
    SPLIT = sys.argv[1]
else:
    SPLIT = "train"

with open(f"data/{SPLIT}_inboxes.json") as file:
    inboxes = json.load(file)
with open(f"data/{SPLIT}_answers.json") as file:
    answers = json.load(file)
with open("prompt.txt") as file:
    prompt = file.read()

model = make_model(MODEL, prompt)
results = []

for name, emails in inboxes.items():
    answer, history = run_agent(model, emails)

    if answer is None:
        passed = False
    else:
        passed = grade(answer, answers[name])["passed"]

    results.append({"inbox": name, "passed": passed, "answer": answer, "history": history})
    print(name, "passed" if passed else "FAILED", answer, flush=True)

correct = sum(1 for r in results if r["passed"])
print("Score:", correct, "out of", len(results))
print("Tokens in and out:", model.input_tokens, model.output_tokens)

with open(f"data/{SPLIT}_results.json", "w") as file:
    json.dump(results, file, indent=2)