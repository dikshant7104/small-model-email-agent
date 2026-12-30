import json

import matplotlib.pyplot as plt

MODELS = ["gemma-4-26b-a4b-it", "gemini-3.1-pro-preview"]
LABELS = ["Small model\n(Gemma 4 26B)", "Big model\n(Gemini 3.1 Pro)"]


def count_passed(prompt_name, model):
    """Return how many test inboxes this setup got right."""
    with open(f"data/test_{prompt_name}_{model}_results.json") as file:
        results = json.load(file)
    return sum(1 for result in results if result["passed"])


original = []
optimized = []
for model in MODELS:
    original.append(count_passed("prompt", model))
    optimized.append(count_passed("best_prompt", model))

print("Original:", original)
print("Optimized:", optimized)

figure, axes = plt.subplots(figsize=(7, 4.5))
left = axes.bar([-0.16, 0.84], original, width=0.3, color="#2a78d6", label="Original prompt")
right = axes.bar([0.16, 1.16], optimized, width=0.3, color="#eb6834", label="Optimized prompt")
axes.bar_label(left, padding=3)
axes.bar_label(right, padding=3)

axes.set_xticks([0, 1], LABELS)
axes.set_ylabel("Inboxes correct (out of 60)")
axes.set_ylim(0, 70)
axes.set_yticks([0, 20, 40, 60])
axes.set_title("A better prompt mattered more than a bigger model", loc="left")
axes.legend(loc="upper center", bbox_to_anchor=(0.5, -0.15), ncols=2, frameon=False)
axes.spines[["top", "right"]].set_visible(False)

figure.savefig("chart.png", dpi=200, bbox_inches="tight")
print("Saved chart.png")
