"""Train on synthetic campus notices. Run from any directory with Python 3."""
import json
import random
from pathlib import Path
from model import HEADS, features, forward, tokens
from background import framed, incidental_examples, neutral_text

ROOT = Path(__file__).resolve().parent
SEED = 41

DEPARTMENTS = {
    "NONE": ["", "", ""],
    "ICT": ["ICT department", "Information and Communication Technology students", "computing department", "ICT", "ICT students", "ICT programme"],
    "EE": ["Electrical Engineering students", "electrical engineering department", "EE department", "EE", "electrical engineering", "EE students"],
    "BUS": ["Business and Accounting students", "business department", "BUS department", "Business", "business students", "BUS"],
    "MECH": ["Mechanical Engineering students", "mechanical engineering department", "MECH department", "Mechanical Engineering", "MECH", "mechanical students"],
    "CIVIL": ["Civil and Building Engineering students", "civil engineering department", "CIVIL department", "Civil Engineering", "CIVIL", "civil students"],
}
STUDIES = {
    "NONE": ["", "", ""],
    "category:VETA": ["VETA trainees", "VETA programme", "VETA students"],
    "category:DIPLOMA": ["diploma students", "diploma programme", "all diploma levels"],
    "category:DEGREE": ["degree students", "degree programme", "all degree levels"],
    "level:L4": ["Level 4", "level four", "NTA 4"],
    "level:L5": ["Level 5", "level five", "NTA 5"],
    "level:L6": ["Level 6", "level six", "NTA 6"],
    "level:L7-1": ["Level 7-1", "level seven one", "NTA 7-1"],
    "level:L7-2": ["Level 7-2", "level seven two", "NTA 7-2"],
    "level:L8": ["Level 8", "level eight", "NTA 8"],
}
RESIDENCES = {
    "NONE": ["", "", ""],
    "HOSTEL": ["college hostel residents", "students staying in hostels", "on campus hostel students",
               "students in college hostels", "students living in the hostel", "hostel students"],
    "NON_HOSTEL": ["students living outside the hostel", "non hostel students", "students not staying in college hostels",
                   "students outside college hostels", "students living off campus", "students who do not live in hostels"],
}
EVENTS = [
    ("Workshop registration", "Register for the workshop"),
    ("Examination timetable", "Check the examination timetable"),
    ("Library orientation", "Attend the library orientation"),
    ("Training session", "Attend the training session"),
    ("Campus meeting", "Join the campus meeting"),
    ("Fee reminder", "Check the fee payment deadline"),
]


def examples():
    train, test = [], []
    rng = random.Random(SEED)
    for department, dep_phrases in DEPARTMENTS.items():
        for study, study_phrases in STUDIES.items():
            for residence, residence_phrases in RESIDENCES.items():
                labels = {"department": department, "studyTarget": study, "residence": residence}
                for event_index, (title, body) in enumerate(EVENTS):
                    for variant in range(3):
                        scope = ", ".join(filter(None, (rng.choice(dep_phrases), rng.choice(study_phrases),
                                                        rng.choice(residence_phrases))))
                        if variant == 0:
                            text = f"{title}. {body}. Audience: {scope or 'all students'}."
                        elif variant == 1:
                            text = f"{body}. This notice is for {scope or 'everyone at the college'}."
                        else:
                            text = f"{title}: {scope or 'all college students'}. {body}."
                        (test if event_index == len(EVENTS) - 1 else train).append((text, labels))
    extra = random.Random(SEED + 1)
    train += incidental_examples(extra, 1500, DEPARTMENTS, STUDIES, RESIDENCES)
    train += [(neutral_text(extra), {"department": "NONE", "studyTarget": "NONE", "residence": "NONE"})
              for _ in range(1200)]
    for _ in range(2000):
        department, study, residence = (extra.choice(list(pool)) for pool in (DEPARTMENTS, STUDIES, RESIDENCES))
        scope = ", ".join(filter(None, (extra.choice(DEPARTMENTS[department]), extra.choice(STUDIES[study]),
                                        extra.choice(RESIDENCES[residence]))))
        labels = {"department": department, "studyTarget": study, "residence": residence}
        train.append((framed(extra, scope) if scope else neutral_text(extra), labels))
    return train, test


def train():
    rng = random.Random(SEED)
    train_set, test_set = examples()
    vocabulary = {word: i for i, word in enumerate(sorted({t for text, _ in train_set for t in tokens(text)}))}
    width = 24
    rand = lambda: rng.uniform(-0.12, 0.12)
    model = {
        "vocabulary": vocabulary, "bias": [0.0] * width,
        "weights": [[rand() for _ in range(width)] for _ in vocabulary],
        "heads": {name: {"weights": [[rand() for _ in range(width)] for _ in labels],
                         "bias": [0.0] * len(labels)} for name, labels in HEADS.items()},
    }
    data = [(features(text, vocabulary), {k: HEADS[k].index(v) for k, v in labels.items()})
            for text, labels in train_set]
    for epoch in range(18):
        rng.shuffle(data)
        rate = 0.045 / (1 + epoch / 9)
        for vector, targets in data:
            hidden, outputs = forward(model, vector)
            dh = [0.0] * width
            for name in HEADS:
                layer = model["heads"][name]
                delta = outputs[name][:]
                delta[targets[name]] -= 1
                for j, error in enumerate(delta):
                    for h in range(width):
                        dh[h] += error * layer["weights"][j][h]
                        layer["weights"][j][h] -= rate * error * hidden[h]
                    layer["bias"][j] -= rate * error
            dh = [d * (1 - h * h) for d, h in zip(dh, hidden)]
            for h in range(width):
                model["bias"][h] -= rate * dh[h]
            for i, value in vector:
                for h in range(width):
                    model["weights"][i][h] -= rate * dh[h] * value
    correct = {name: 0 for name in HEADS}
    for text, labels in test_set:
        _, outputs = forward(model, features(text, vocabulary))
        for name, classes in HEADS.items():
            predicted = classes[max(range(len(classes)), key=outputs[name].__getitem__)]
            correct[name] += predicted == labels[name]
    metrics = {name: round(n / len(test_set), 3) for name, n in correct.items()}
    model["evaluation"] = {"kind": "synthetic held-out event, same audience phrases and label combinations; "
                                   "run evaluate.py for realistic notices",
                           "examples": len(test_set), "accuracy": metrics}
    (ROOT / "model.json").write_text(json.dumps(rounded(model), separators=(",", ":")))
    print(json.dumps(model["evaluation"], indent=2))


def rounded(value):
    if isinstance(value, float):
        return round(value, 5)
    if isinstance(value, list):
        return [rounded(item) for item in value]
    if isinstance(value, dict):
        return {key: rounded(item) for key, item in value.items()}
    return value


if __name__ == "__main__":
    train()
