"""Connects the agent loop to a real AI model over the internet."""
import json
import random
import time
import urllib.error
import urllib.request


def load_settings(path=".env"):
    """Read BASE_URL and API_KEY from the .env file."""
    settings = {}
    with open(path) as file:
        for line in file:
            if "=" in line and not line.startswith("#"):
                name, value = line.strip().split("=", 1)
                settings[name.strip()] = value.strip().strip("\"'")
    if not settings.get("BASE_URL") or not settings.get("API_KEY"):
        raise SystemExit("Please fill in BASE_URL and API_KEY in the .env file.")
    return settings


def build_messages(prompt, history):
    """Turn the agent's history into a chat the model can read."""
    messages = [
        {"role": "system", "content": prompt},
        {"role": "user", "content": "Start now."},
    ]
    for step in history:
        messages.append({"role": "assistant", "content": json.dumps(step["action"])})
        messages.append({"role": "user", "content": "Result: " + json.dumps(step["response"])})
    return messages


def parse_action(text):
    """Turn the model's reply into an action the agent loop understands."""
    text = text or ""
    invalid = {"tool": "invalid_reply", "input": text}
    try:
        action = json.loads(text[text.index("{"):text.rindex("}") + 1])
    except ValueError:
        return invalid

    if "answer" in action:
        answer = action["answer"]
        is_good = isinstance(answer, list) and all(isinstance(item, dict) for item in answer)
        return action if is_good else invalid
    if "tool" not in action or "input" not in action:
        return invalid
    if action["tool"] == "search_email" and not isinstance(action["input"], str):
        return invalid
    return action


def send(url, api_key, body, timeout=60, tries=12):
    """Send one request, waiting and retrying if the server is busy."""
    request = urllib.request.Request(
        url,
        data=json.dumps(body).encode(),
        headers={"Authorization": "Bearer " + api_key, "Content-Type": "application/json"},
    )
    timeouts = 0
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(request, timeout=timeout) as reply:
                return json.load(reply)
        except urllib.error.HTTPError as error:
            is_busy = error.code == 429 or error.code >= 500
            if not is_busy or attempt == tries - 1:
                message = error.read().decode(errors="replace")[:300]
                raise SystemExit(f"The server refused the request ({error.code}): {message}")
            # Wait longer each time, up to a minute. The random part stops requests retrying together.
            wait = min(5 * 2 ** attempt, 60) + random.uniform(0, 3)
            if attempt >= 3:
                print("  Still waiting for the model (this is normal)...", flush=True)
            time.sleep(wait)
        except (urllib.error.URLError, TimeoutError) as error:
            timeouts += 1
            if timeouts == 5 or attempt == tries - 1:
                raise SystemExit(f"Could not reach the server: {error}")
            print("  No reply in time, asking again...", flush=True)


def make_model(name, prompt):
    """Create a model that run_agent can use. It also counts its tokens."""
    settings = load_settings()
    url = settings["BASE_URL"].rstrip("/") + "/chat/completions"

    def model(history):
        body = {"model": name, "messages": build_messages(prompt, history), "max_tokens": 8000}
        reply = send(url, settings["API_KEY"], body)
        if not reply.get("choices"):
            raise SystemExit(f"The server sent no answer: {str(reply.get('error'))[:300]}")
        usage = reply.get("usage") or {}
        model.input_tokens += usage.get("prompt_tokens", 0)
        model.output_tokens += usage.get("completion_tokens", 0)
        return parse_action(reply["choices"][0]["message"].get("content"))

    model.input_tokens = 0
    model.output_tokens = 0
    return model


def ask(name, question):
    """Ask a model one plain question and return its reply as text."""
    settings = load_settings()
    url = settings["BASE_URL"].rstrip("/") + "/chat/completions"
    body = {
        "model": name,
        "messages": [{"role": "user", "content": question}],
        "max_tokens": 16000,  # a limit, so one reply can't use up the credit
    }
    reply = send(url, settings["API_KEY"], body, timeout=300)
    if not reply.get("choices"):
        raise SystemExit(f"The server sent no answer: {str(reply.get('error'))[:300]}")
    usage = reply.get("usage") or {}
    print("Strong model tokens in and out:", usage.get("prompt_tokens"), usage.get("completion_tokens"))
    return reply["choices"][0]["message"].get("content") or ""
