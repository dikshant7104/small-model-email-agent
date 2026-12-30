import json
import sys
from concurrent.futures import ThreadPoolExecutor

from agent import run_agent
from grader import grade
from model import load_settings, make_model


def load(path):
    with open(path) as file:
        return json.load(file)


def score_prompt(prompt, split, model_name):
    """Run every inbox in a split with this prompt. Return the score and the results."""
    inboxes = load(f"data/{split}_inboxes.json")
    answers = load(f"data/{split}_answers.json")
    model = make_model(model_name, prompt)

    def run_one(name):
        answer, history = run_agent(model, inboxes[name])
        if answer is None:
            passed = False
        else:
            passed = grade(answer, answers[name])["passed"]

        print(name, "passed" if passed else "FAILED", flush=True)
        return {"inbox": name, "passed": passed, "answer": answer, "history": history}

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(run_one, inboxes))

    correct = sum(1 for result in results if result["passed"])
    print("Tokens in and out:", model.input_tokens, model.output_tokens)
    return correct, results


if __name__ == "__main__":
    split = sys.argv[1] if len(sys.argv) > 1 else "val"
    prompt_name = sys.argv[2] if len(sys.argv) > 2 else "best_prompt"
    model_name = sys.argv[3] if len(sys.argv) > 3 else load_settings()["MODEL"]
    short_name = model_name.split("/")[-1]

    with open(f"{prompt_name}.txt") as file:
        prompt = file.read()

    correct, results = score_prompt(prompt, split, model_name)
    print(short_name, "with", prompt_name, "on", split, "- score:", correct, "out of", len(results))

    with open(f"data/{split}_{prompt_name}_{short_name}_results.json", "w") as file:
        json.dump(results, file, indent=2)