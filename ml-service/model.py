"""Small feed-forward neural classifier for notice audience suggestions.

The model uses normalized word and bigram counts and one tanh hidden layer.
Each audience field has its own softmax output. No student records are used.
"""
import math
import re

HEADS = {
    "department": ["NONE", "ICT", "EE", "BUS", "MECH", "CIVIL"],
    "studyTarget": ["NONE", "category:VETA", "category:DIPLOMA", "category:DEGREE",
                    "level:L4", "level:L5", "level:L6", "level:L7-1", "level:L7-2", "level:L8"],
    "residence": ["NONE", "HOSTEL", "NON_HOSTEL"],
}


def tokens(text):
    text = text.lower()
    numbers = {"four": "4", "five": "5", "six": "6", "seven": "7", "eight": "8",
               "one": "1", "two": "2"}
    text = re.sub(r"\b(level|nta)\s+(four|five|six|seven|eight)\b",
                  lambda m: m[1] + " " + numbers[m[2]], text)
    text = re.sub(r"\b(level|nta)\s+7\s*[- ]\s*(one|two|1|2)\b",
                  lambda m: "level 7 " + numbers.get(m[2], m[2]), text)
    text = re.sub(r"\bl(4|5|6|8)\b", r"level \1", text)
    text = re.sub(r"\bl7[- ]([12])\b", r"level 7 \1", text)
    text = re.sub(r"\bnta\s+(4|5|6|8)\b", r"level \1", text)
    words = re.findall(r"[a-z0-9]+", text)
    return words + [a + "_" + b for a, b in zip(words, words[1:])]


def features(text, vocabulary):
    counts = {}
    for token in tokens(text):
        index = vocabulary.get(token)
        if index is not None:
            counts[index] = counts.get(index, 0) + 1
    # Limit repeated words and normalize document length.
    values = {i: 1 + math.log(n) for i, n in counts.items()}
    norm = math.sqrt(sum(v * v for v in values.values())) or 1
    return [(i, v / norm) for i, v in values.items()]


def forward(model, vector):
    hidden = [math.tanh(b + sum(model["weights"][i][h] * v for i, v in vector))
              for h, b in enumerate(model["bias"])]
    outputs = {}
    for name, layer in model["heads"].items():
        logits = [b + sum(w * h for w, h in zip(row, hidden))
                  for row, b in zip(layer["weights"], layer["bias"])]
        peak = max(logits)
        exp = [math.exp(x - peak) for x in logits]
        outputs[name] = [x / sum(exp) for x in exp]
    return hidden, outputs


def predict(model, text, threshold=0.65):
    vector = features(text, model["vocabulary"])
    if not vector:
        return {name: {"value": None, "confidence": None} for name in HEADS}
    _, outputs = forward(model, vector)
    result = {}
    for name, labels in HEADS.items():
        probabilities = outputs[name]
        index = max(range(len(labels)), key=probabilities.__getitem__)
        label, confidence = labels[index], probabilities[index]
        result[name] = {
            "value": label if label != "NONE" and confidence >= threshold else None,
            "confidence": round(confidence, 3),
        }
    return result

LOAN_LABELS = ["NONE", "HESLB", "PRIVATE", "GOVERNMENT_SPONSORED"]


def predict_loan(model, text, threshold=0.8):
    vector = features(text, model["vocabulary"])
    if not vector:
        return {"value": None, "confidence": None}
    _, outputs = forward(model, vector)
    probabilities = outputs["loanStatus"]
    index = max(range(len(LOAN_LABELS)), key=probabilities.__getitem__)
    value, confidence = LOAN_LABELS[index], probabilities[index]
    return {"value": value if value != "NONE" and confidence >= threshold else None,
            "confidence": round(confidence, 3)}
