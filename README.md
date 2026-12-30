# Small Model Email Agent

An AI agent that finds job interviews and assessments in an email inbox, plus an optimizer that improves the agent's instructions automatically.

**Result: a better prompt took a small model from 24 to 59 correct out of 60 unseen test inboxes. A large model with the same prompt got 60, at about 63 times the cost.**

![Chart of test scores for both models with the original and optimized prompts](chart.png)

This is a small-scale project based on the paper [Better Harnesses, Smaller Models: Building 90% Cheaper Agents via Automated Harness Adaptation](https://arxiv.org/abs/2607.08938). The method comes from its authors. The email task, the data and the code here are separate from theirs.

## The question

The paper optimizes the setup around small models (the "harness") and compares them with large models using a generic one. I wanted to know: **does the small model still hold up if the large model gets the better prompt too?**

On this task, it does.

## Results

Each setup was run once on 60 test inboxes that were not used to write or choose the prompts.

| Model | Prompt | Correct | Cost per inbox |
|---|---|---|---|
| Gemma 4 26B (small) | Original | 24 / 60 (40%) | $0.0002 |
| Gemma 4 26B (small) | Optimized | **59 / 60 (98%)** | $0.0006 |
| Gemini 3.1 Pro (large) | Original | 26 / 60 (43%) | $0.0430 |
| Gemini 3.1 Pro (large) | Optimized | **60 / 60 (100%)** | $0.0387 |

An inbox only counts as correct if every company, type and date is right, with nothing extra. Costs are calculated from token counts and OpenRouter prices in December 2026.

### Why the original prompt failed

| Reason | Small model | Large model |
|---|---|---|
| Never opened an email it needed | 35 | 19 |
| Ran out of steps without answering | 0 | 15 |
| Other | 1 | 0 |
| **Total failed inboxes** | **36** | **34** |

Both models mostly searched for "interview" and "assessment", so they missed emails that said "phone screen", "OA" or "coding challenge". The optimizer found this by reading failed runs, and added those search words to the prompt.

## How it works

**The agent** has two tools, `search_email` and `read_email`, and up to 15 steps to give its answer.

**The optimizer** repeats this for up to three rounds:

1. Run the agent on the 20 training inboxes and collect its failures.
2. Ask a strong model to read them and write a better prompt.
3. Score the new prompt on the 20 validation inboxes.
4. Keep it only if it beats the best score so far.

| Round | Validation score |
|---|---|
| Original prompt | 7 / 20 |
| 1 | 16 / 20 |
| 2 | 19 / 20 |
| 3 | 20 / 20 |

The 60 test inboxes were used only at the end, after the final prompt was chosen.

## Limitations

- **The emails are synthetic.** The tricky cases were designed for this project, and real inboxes would be messier.
- **It is one task with one test run per setup.** Scores vary a little between runs, so a gap of one inbox is not meaningful.
- **The prompt was optimized for the small model** and then reused for the large one.
- **The prompt assumes one event of each type per company.** That is true in this data, but not always in real life.
- **The optimizer is simpler than the paper's.** It only changes the prompt and always builds on the best one so far, while the paper also adapts other parts of the harness and keeps a pool of candidates.

## Run it yourself

You need Python 3 and an [OpenRouter](https://openrouter.ai) API key.

```bash
git clone https://github.com/dikshant7104/small-model-email-agent.git
cd small-model-email-agent
python3 -m pip install -r requirements.txt
cp .env.example .env
```

Add your key to `.env`. It is ignored by Git, so it stays on your computer.

These are free and don't need a key:

```bash
python3 -m pytest      # run the tests
python3 charts.py      # rebuild the chart from the saved results
```

These call paid models:

```bash
python3 evaluate.py val best_prompt    # score a prompt on the validation inboxes
python3 optimizer.py                   # run the optimizer (replaces best_prompt.txt)
```

To use another model, add its name: `python3 evaluate.py val best_prompt google/gemini-3.1-pro-preview`

## Main files

| File | What it does |
|---|---|
| `agent.py` | The agent loop |
| `tools.py` | The search and read tools |
| `optimizer.py` | Improves the prompt automatically |
| `evaluate.py` | Scores a prompt and model on a set of inboxes |
| `grader.py` | Compares an answer with the answer key |
| `make_data.py` | Creates the 100 synthetic inboxes |
| `prompt.txt`, `best_prompt.txt` | The original and optimized prompts |
| `data/` | Inboxes, answer keys and the results of the runs |

## Credits

The method is from the paper linked above. I built this project to learn AI engineering, with Claude Code as a tutor and coding assistant. It wrote the data generator, grader, model connection and chart code, and drafted this README. I wrote the tools and agent loop, and built the evaluation and optimizer scripts from its starter code.
