import json

from agent import run_agent
from grader import grade
from model import make_model

MODEL = "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free"
INBOX = "inbox_1"

with open("data/inboxes.json") as file:
    inboxes = json.load(file)
with open("data/answers.json") as file:
    answers = json.load(file)
with open("prompt.txt") as file:
    prompt = file.read()

model = make_model(MODEL, prompt)
answer, history = run_agent(model, inboxes[INBOX])

for step in history:
    print(step)
print("Answer:", answer)

if answer is None:
    print("Grade: failed, the agent ran out of steps")
else:
    print("Grade:", grade(answer, answers[INBOX]))

print("Tokens in and out:", model.input_tokens, model.output_tokens)