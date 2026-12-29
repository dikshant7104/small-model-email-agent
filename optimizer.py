import json

from evaluate import load, score_prompt
from model import ask, load_settings

ROUNDS = 3

def propose_prompt(prompt, failures,memory):
    question = f"""You improve the instructions of an AI agent that reads email inboxes.

The agent's current instructions:
{prompt}

These are runs where the agent failed:
{json.dumps(failures)}

Earlier attempts and their validation scores. Don't repeat ideas that didn't help:
{json.dumps(memory)}

First work out why the agent failed. Then write better instructions that fix the causes.

Rules:
- Give general advice. Never mention company names, dates or emails from these examples.
- The agent has only the two tools described, and at most 15 steps.
- Keep the last four lines about the JSON format exactly as they are.
- Reply with only the new instructions, and nothing else.
"""
    name = load_settings()["STRONG_MODEL"]
    return ask(name, question)


def collect_failures(results):    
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

def optimize(prompt, model_name):
    best_prompt = prompt
    best_score, _ = score_prompt(prompt, "val", model_name)
    memory = [{"round": 0, "prompt": prompt, "val_score": best_score, "kept": True}]

    for round_number in range(1, ROUNDS + 1):
        train_score, results = score_prompt(best_prompt, "train", model_name)
        failures = collect_failures(results)
        if not failures:
            print("No train failures left to learn from.")
            break

        new_prompt = propose_prompt(best_prompt, failures, memory)
        new_score, _ = score_prompt(new_prompt, "val", model_name)

        kept = new_score > best_score

        if kept:
            best_prompt = new_prompt
            best_score = new_score

        memory.append({"round": round_number, "prompt": new_prompt, "val_score": new_score, "kept": kept})
        print("Round", round_number, "- validation:", new_score, "- kept:", kept)

        with open("data/optimizer_log.json", "w") as file:
            json.dump(memory, file, indent=2)

    return best_prompt, best_score


if __name__ == "__main__":
    with open("prompt.txt") as file:
        prompt = file.read()

    best_prompt, best_score = optimize(prompt, load_settings()["MODEL"])

    with open("best_prompt.txt", "w") as file:
        file.write(best_prompt)
    print("Best validation score:", best_score)
