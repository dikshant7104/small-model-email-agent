import json

from agent import run_agent
from grader import grade
from model import load_settings, make_model

MODEL =load_settings()["MODEL"]

with open("data/inboxes.json") as file:
    inboxes = json.load(file)
with open("data/answers.json") as file:
    answers = json.load(file)
with open("prompt.txt") as file:
    prompt = file.read()

model = make_model(MODEL, prompt)
results = []

for name, emails in inboxes.items():
    answer, history = run_agent(model, emails)

    # YOUR CODE 1: if answer is None, set passed to False.
    #              Otherwise, grade it and store the "passed" value in passed.
    if answer is None:
        passed = False
    else:
        passed = grade(answer, answers[name])["passed"]

    results.append({"inbox": name, "passed": passed, "answer": answer, "history": history})
    print(name, "passed" if passed else "FAILED", answer, flush=True)

# YOUR CODE 2: count how many results passed, and store it in correct
correct = sum(1 for r in results if r["passed"])
print("Score:", correct, "out of", len(results))
print("Tokens in and out:", model.input_tokens, model.output_tokens)

with open("results.json", "w") as file:
    json.dump(results, file, indent=2)