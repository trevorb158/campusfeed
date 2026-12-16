"""Train a separate neural head for loan-audience wording using synthetic notices."""
import json
import random
from pathlib import Path
from model import features, forward, tokens
from background import framed, neutral_text

ROOT = Path(__file__).resolve().parent
LABELS = ["NONE", "HESLB", "PRIVATE", "GOVERNMENT_SPONSORED"]
PHRASES = {
    "NONE": ["all students", "all diploma students", "ICT students", "college hostel residents",
             "students in the library", "everyone at the college"],
    "HESLB": ["HESLB loan recipients", "students with HESLB loans", "government loan beneficiaries",
              "students funded by HESLB", "HESLB funded students", "students receiving government loans"],
    "PRIVATE": ["privately funded students", "students paying their own fees", "self funded students",
                "students with private sponsorship", "private funding students", "students funded privately"],
    "GOVERNMENT_SPONSORED": ["government sponsored students", "students sponsored by the government",
                "students on government sponsorship", "government sponsorship beneficiaries",
                "students with government sponsorship", "government funded scholarship students"],
}
EVENTS = [("Funding briefing", "Attend the briefing"), ("Fee support meeting", "Review the meeting details"),
          ("Student finance session", "Check the session timetable"), ("Accounts office visit", "Contact the accounts office"),
          ("Funding records update", "Check the office hours")]


def main():
    rng = random.Random(87)
    train, test = [], []
    for label, phrases in PHRASES.items():
        for phrase in phrases:
            for i, (title, action) in enumerate(EVENTS):
                for text in (f"{title} for {phrase}. {action}.", f"{action}. Audience: {phrase}.",
                             f"This notice is for {phrase}. {title}."):
                    (test if i == len(EVENTS) - 1 else train).append((text, label))
    # Ordinary notices and non-funding audiences teach the network to stay silent.
    extra = random.Random(88)
    non_funding = ["Level 6 Civil students", "ICT diploma students", "degree trainees", "students staying in hostels",
                   "VETA students", "Electrical Engineering students", "students outside the hostel",
                   "all first-year students"]
    train += [(neutral_text(extra), "NONE") for _ in range(1200)]
    train += [(framed(extra, extra.choice(non_funding)), "NONE") for _ in range(600)]
    for label, phrases in PHRASES.items():
        if label != "NONE":
            train += [(framed(extra, extra.choice(phrases)), label) for _ in range(250)]
    vocabulary = {word: i for i, word in enumerate(sorted({t for text, _ in train for t in tokens(text)}))}
    width = 16
    rand = lambda: rng.uniform(-0.12, 0.12)
    model = {"vocabulary": vocabulary, "bias": [0.0] * width,
             "weights": [[rand() for _ in range(width)] for _ in vocabulary],
             "heads": {"loanStatus": {"weights": [[rand() for _ in range(width)] for _ in LABELS],
                                      "bias": [0.0] * len(LABELS)}}}
    data = [(features(text, vocabulary), LABELS.index(label)) for text, label in train]
    for epoch in range(55):
        rng.shuffle(data)
        rate = 0.06 / (1 + epoch / 25)
        for vector, target in data:
            hidden, outputs = forward(model, vector)
            layer = model["heads"]["loanStatus"]
            delta = outputs["loanStatus"][:]
            delta[target] -= 1
            dh = [sum(delta[j] * layer["weights"][j][h] for j in range(len(LABELS))) * (1 - hidden[h] ** 2)
                  for h in range(width)]
            for j, error in enumerate(delta):
                layer["bias"][j] -= rate * error
                for h in range(width):
                    layer["weights"][j][h] -= rate * error * hidden[h]
            for h in range(width):
                model["bias"][h] -= rate * dh[h]
            for index, value in vector:
                for h in range(width):
                    model["weights"][index][h] -= rate * dh[h] * value
    correct = 0
    for text, label in test:
        _, out = forward(model, features(text, vocabulary))
        correct += LABELS[max(range(len(LABELS)), key=out["loanStatus"].__getitem__)] == label
    model["evaluation"] = {"synthetic_held_out_event_accuracy": round(correct / len(test), 3), "examples": len(test)}
    (ROOT / "loan-model.json").write_text(json.dumps(rounded(model), separators=(",", ":")))
    print(model["evaluation"])


def rounded(value):
    if isinstance(value, float):
        return round(value, 5)
    if isinstance(value, list):
        return [rounded(item) for item in value]
    if isinstance(value, dict):
        return {key: rounded(item) for key, item in value.items()}
    return value


if __name__ == "__main__":
    main()
