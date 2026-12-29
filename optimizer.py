import json
from model import load_settings,ask


def load(path):
    with open(path) as file:
        return json.load(file)

def propose_prompt(prompt, failures):
    question = f"""You improve the instructions of an AI agent that reads email inboxes.

The agent's current instructions:
{prompt}

These are runs where the agent failed:
{json.dumps(failures)}

First work out why the agent failed. Then write better instructions that fix the causes.

Rules:
- Give general advice. Never mention company names, dates or emails from these examples.
- The agent has only the two tools described, and at most 15 steps.
- Keep the last four lines about the JSON format exactly as they are.
- Reply with only the new instructions, and nothing else.
"""
    name = load_settings()["STRONG_MODEL"]
    return ask(name, question)
def collect_failures():
    results = load("data/train_results.json")
    inboxes = load("data/train_inboxes.json")
    answers = load("data/train_answers.json")

    failures = []
    for result in results:
        name = result["inbox"]
        if not result["passed"]:
            failures.append({
                "emails": inboxes[name],
                "correct_answer": answers[name],
                "agent_answer": result["answer"],
                "history": result["history"],
            })
    return failures


if __name__ == "__main__":
    with open("prompt.txt") as file:
        prompt = file.read()

    new_prompt = propose_prompt(prompt, collect_failures())
    print(new_prompt)

    with open("prompt_v2.txt", "w") as file:
        file.write(new_prompt)