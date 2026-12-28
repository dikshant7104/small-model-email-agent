from tools import search_email, read_email

def run_agent(model,emails,max_steps=10):
    history = []
    for step in range(max_steps):
        action = model(history)

        if "answer" in action:
            return action["answer"], history
        elif action["tool"] == "search_email":
            response = search_email(emails, action["input"])
        elif action["tool"] == "read_email":
            response = read_email(emails, action["input"])
        else:
            response = {"error": "Unknown action"}
        history.append({"step": step + 1, "action": action, "response": response})

    return None, history