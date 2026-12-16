"""Evaluate audience suggestion engines on hand-written notices (eval_*.json).

Scores are per field and count suggestions the way staff experience them:
  targets     notices whose gold label for the field is set
  suggested   notices where the engine offered a value
  correct     offered value equals the gold value
  wrong       offered a value, but a different one was expected
  invented    offered a value for a notice with no target in that field (a false suggestion)
  missed      engine abstained although a target exists (safe: staff choose manually)
  precision   correct / suggested        recall   correct / targets
A notice is "harmful" when at least one field is wrong or invented. That is the number that matters
most: a missed suggestion costs a few clicks, a false one can send a notice to the wrong students.

Sets (all hand-written; see the README for the labelling convention):
  dev       iterated on while building the mention engine
  holdout   written first and scored only for the final report (sha256 printed below)
  demo      the reviewed targets of scripts/seed-rich-demo-notices.py
  legacy    the 32 notices the previous session wrote and tuned against

Usage: python3 ml-service/evaluate.py [-v] [--engine audience|legacy|both] [--sets dev,demo,legacy]
       [--audience-model PATH] [--model PATH] [--loan-model PATH] [--json PATH]
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
SETS = {"dev": "eval_dev.json", "holdout": "eval_holdout.json", "demo": "eval_demo.json", "legacy": "eval_notices.json"}
FIELDS = ("department", "studyTarget", "residence", "loanStatus")


def legacy_engine(model_path, loan_path):
    from model import predict, predict_loan
    model = json.loads(Path(model_path).read_text())
    loan = json.loads(Path(loan_path).read_text())

    def run(title, body):
        text = title + ". " + body
        result = predict(model, text)
        result["loanStatus"] = predict_loan(loan, text)
        return result
    return run, ("department", "studyTarget", "residence", "loanStatus")


def audience_engine(model_path):
    import audience
    model = audience.load_model(model_path)

    def run(title, body):
        return audience.suggest(model, title, body, genders=False)
    return run, FIELDS


def evaluate(run, fields, notices):
    stats = {f: {"targets": 0, "suggested": 0, "correct": 0, "wrong": 0, "invented": 0, "missed": 0} for f in fields}
    harmful, exact, details = [], 0, []
    by_kind = {}
    for notice in notices:
        result = run(notice["title"], notice["body"])
        bad = False
        perfect = True
        for field in fields:
            want, got = notice.get(field), result[field]["value"]
            s = stats[field]
            s["targets"] += want is not None
            s["suggested"] += got is not None
            s["correct"] += got is not None and got == want
            if got is not None and got != want:
                s["wrong" if want is not None else "invented"] += 1
                bad = True
            elif want is not None and got is None:
                s["missed"] += 1
            if got != want:
                perfect = False
                details.append({"title": notice["title"], "kind": notice.get("kind", "legacy"), "field": field,
                                "want": want, "got": got, "confidence": result[field].get("confidence"),
                                "note": result[field].get("note"), "evidence": result[field].get("evidence")})
        kind = by_kind.setdefault(notice.get("kind", "legacy"), [0, 0])
        kind[1] += 1
        if bad:
            harmful.append(notice["title"])
            kind[0] += 1
        exact += perfect
    return {"notices": len(notices), "fields": stats, "harmful": len(harmful), "exact": exact, "by_kind": by_kind,
            "details": details, "harmful_titles": harmful}


def show(label, report, verbose):
    print(f"{label}: {report['notices']} notices, exact match {report['exact']}, "
          f"notices with a wrong or invented suggestion {report['harmful']}")
    print(f"  {'field':12} {'targets':>7} {'suggested':>9} {'correct':>7} {'wrong':>5} {'invented':>8} {'missed':>6} "
          f"{'precision':>9} {'recall':>6}")
    for field, s in report["fields"].items():
        precision = f"{s['correct'] / s['suggested']:.2f}" if s["suggested"] else "n/a"
        recall = f"{s['correct'] / s['targets']:.2f}" if s["targets"] else "n/a"
        print(f"  {field:12} {s['targets']:7} {s['suggested']:9} {s['correct']:7} {s['wrong']:5} {s['invented']:8} "
              f"{s['missed']:6} {precision:>9} {recall:>6}")
    print("  harmful by kind: " + ", ".join(f"{k} {bad}/{n}" for k, (bad, n) in report["by_kind"].items()))
    if verbose:
        for d in report["details"]:
            extra = f" [{d['evidence']}]" if d["evidence"] and d["got"] else (f" ({d['note']})" if d["note"] else "")
            print(f"    {d['kind']:11} {d['title'][:34]:34} {d['field']:12} wanted={d['want']} got={d['got']} "
                  f"({d['confidence']}){extra}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--engine", choices=["audience", "legacy", "both"], default="audience")
    parser.add_argument("--sets", default="dev,demo,legacy",
                        help="Comma-separated sets. Holdout is only read when explicitly requested.")
    parser.add_argument("--audience-model", default=str(HERE / "audience-model.json"))
    parser.add_argument("--model", default=str(HERE / "model.json"))
    parser.add_argument("--loan-model", default=str(HERE / "loan-model.json"))
    parser.add_argument("--json", help="write the full report as JSON")
    parser.add_argument("-v", "--verbose", action="store_true", help="list every wrong, invented or missed field")
    args = parser.parse_args()
    names = list(SETS) if args.sets == "all" else args.sets.split(",")
    if any(name not in SETS for name in names):
        parser.error("Unknown evaluation set")
    engines = {}
    if args.engine in ("legacy", "both"):
        engines["legacy"] = legacy_engine(args.model, args.loan_model)
    if args.engine in ("audience", "both"):
        engines["audience"] = audience_engine(args.audience_model)
    reports = {}
    for name in names:
        path = HERE / SETS[name]
        if not path.exists():
            parser.error(f"Evaluation set is unavailable: {SETS[name]}")
        digest = hashlib.sha256(path.read_bytes()).hexdigest()[:12]
        notices = json.loads(path.read_text())
        for engine, (run, fields) in engines.items():
            report = evaluate(run, fields, notices)
            reports[f"{engine}/{name}"] = report
            show(f"[{engine}] {name} ({SETS[name]} sha256 {digest}...)", report, args.verbose)
            print()
    if args.json:
        Path(args.json).write_text(json.dumps(reports, indent=1))


if __name__ == "__main__":
    main()
