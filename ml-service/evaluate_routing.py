"""Measure automatic publication decisions on the permitted hand-written sets."""
import json
from pathlib import Path

import audience
from routing import ROUTE_FIELDS, route

ROOT = Path(__file__).resolve().parent


def main():
    model = audience.load_model()
    for name, filename in (("dev", "eval_dev.json"), ("demo", "eval_demo.json"), ("legacy", "eval_notices.json")):
        notices = json.loads((ROOT / filename).read_text())
        counts = {"automatic": 0, "exact": 0, "incorrect": 0, "unscored": 0, "review": 0}
        for notice in notices:
            decision = route(model, notice["title"], notice["body"])
            if not decision["ready"]:
                counts["review"] += 1
                continue
            counts["automatic"] += 1
            selected = decision["audience"]
            if any(selected.get(field) != notice.get(field) for field in ROUTE_FIELDS if field in notice):
                counts["incorrect"] += 1
            elif "gender" not in notice and selected.get("gender") is not None:
                counts["unscored"] += 1
            else:
                counts["exact"] += 1
        print(name, "notices", len(notices), counts)


if __name__ == "__main__":
    main()
