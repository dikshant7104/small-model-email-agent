import json


def load(path):
    with open(path) as file:
        return json.load(file)


def collect_failures():
    results = load("data/train_results.json")
    inboxes = load("data/train_inboxes.json")
    answers = load("data/train_answers.json")

    failures = []
    for result in results:
        name = result["inbox"]
        # YOUR CODE: if this result did NOT pass, add a dictionary to failures with:
        #   "emails": the inbox's emails
        #   "correct_answer": the right answer
        #   "agent_answer": what the agent said
        #   "history": the steps it took
    return failures


if __name__ == "__main__":
    failures = collect_failures()
    print("Failures:", len(failures))
    print(failures[0]["correct_answer"])
    print(failures[0]["agent_answer"])