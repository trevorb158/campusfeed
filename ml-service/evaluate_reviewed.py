"""Evaluate a local, de-identified and independently labelled notice set."""
import argparse
import hashlib
import json
import os
import tempfile
from pathlib import Path

import audience
import routing

ROOT = Path(__file__).resolve().parent
FIELDS = routing.ROUTE_FIELDS
VALUES = {
    "department": {"ICT", "EE", "BUS", "MECH", "CIVIL"},
    "studyTarget": {"level:L4", "level:L5", "level:L6", "level:L7-1", "level:L7-2", "level:L8",
                    "category:VETA", "category:DIPLOMA", "category:DEGREE"},
    "residence": {"HOSTEL", "NON_HOSTEL"},
    "loanStatus": {"HESLB", "PRIVATE", "GOVERNMENT_SPONSORED"},
    "gender": {"MALE", "FEMALE"},
}


def validate(data):
    if not isinstance(data, dict) or data.get("schemaVersion") != 1:
        raise ValueError("Expected schemaVersion 1.")
    attestations = data.get("attestations")
    if not isinstance(attestations, dict) or any(attestations.get(key) is not True
            for key in ("permissionToUse", "deidentified", "labelsReviewed")):
        raise ValueError("Confirm permission, de-identification and independent label review first.")
    notices = data.get("notices")
    if not isinstance(notices, list) or not notices:
        raise ValueError("Provide at least one reviewed notice.")
    seen = set()
    for index, notice in enumerate(notices, 1):
        if not isinstance(notice, dict) or set(notice) != {"title", "body", "audience"}:
            raise ValueError(f"Notice {index}: expected title, body and audience only.")
        title, body, labels = notice["title"], notice["body"], notice["audience"]
        if not isinstance(title, str) or not title.strip() or len(title) > 180:
            raise ValueError(f"Notice {index}: invalid title.")
        if not isinstance(body, str) or not body.strip() or len(body) > 10000:
            raise ValueError(f"Notice {index}: invalid body.")
        if not isinstance(labels, dict) or set(labels) != set(FIELDS):
            raise ValueError(f"Notice {index}: provide every audience field, using null for unrestricted.")
        if any(value is not None and (not isinstance(value, str) or value not in VALUES[field])
               for field, value in labels.items()):
            raise ValueError(f"Notice {index}: unknown audience value.")
        key = (" ".join(title.lower().split()), " ".join(body.lower().split()))
        if key in seen:
            raise ValueError(f"Notice {index}: duplicate notice.")
        seen.add(key)
    return notices


def model_fingerprint():
    digest = hashlib.sha256()
    for name in ("audience-model.json", "audience.py", "routing.py"):
        digest.update(name.encode() + b"\0" + (ROOT / name).read_bytes())
    return digest.hexdigest()


def summarize(model, notices):
    fields = {field: dict.fromkeys(("targets", "suggested", "correct", "wrong", "invented", "missed"), 0)
              for field in FIELDS}
    routing_counts = dict.fromkeys(("automatic", "exact", "incorrect", "review"), 0)
    exact = harmful = 0
    for notice in notices:
        labels = notice["audience"]
        predictions = audience.suggest(model, notice["title"], notice["body"], genders=True)
        matches = True
        false_suggestion = False
        for field in FIELDS:
            want, got = labels[field], predictions[field]["value"]
            counts = fields[field]
            counts["targets"] += want is not None
            counts["suggested"] += got is not None
            counts["correct"] += got is not None and got == want
            if got != want:
                matches = False
                if got is None:
                    counts["missed"] += 1
                else:
                    counts["wrong" if want is not None else "invented"] += 1
                    false_suggestion = True
        exact += matches
        harmful += false_suggestion
        decision = routing.route(model, notice["title"], notice["body"])
        if decision["ready"]:
            routing_counts["automatic"] += 1
            correct = all(decision["audience"].get(field) == labels[field] for field in FIELDS)
            routing_counts["exact" if correct else "incorrect"] += 1
        else:
            routing_counts["review"] += 1
    return {"schemaVersion": 1, "modelVersion": model["version"], "modelFingerprint": model_fingerprint(),
            "notices": len(notices), "exact": exact, "harmful": harmful, "fields": fields,
            "routing": routing_counts}


def write_private(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as temporary:
        name = temporary.name
        try:
            json.dump(data, temporary, indent=2)
            temporary.write("\n")
        except BaseException:
            os.unlink(name)
            raise
    try:
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True, help="Private reviewed notice JSON")
    parser.add_argument("--output", type=Path, required=True, help="Aggregate summary JSON")
    args = parser.parse_args()
    if args.input.resolve() == args.output.resolve():
        parser.error("Input and output must be different files.")
    try:
        notices = validate(json.loads(args.input.read_text()))
        summary = summarize(audience.load_model(), notices)
        write_private(args.output, summary)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(f"Saved aggregate results for {summary['notices']} notices to {args.output}")


if __name__ == "__main__":
    main()
