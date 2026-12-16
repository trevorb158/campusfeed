"""Export aggregate metrics from a fresh local evaluation. Never opens the holdout."""
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SETS = ("dev", "demo", "legacy")
ENGINES = ("legacy", "audience")
FIELDS = ("department", "studyTarget", "residence", "loanStatus")
COUNTS = ("targets", "suggested", "correct", "wrong", "invented", "missed")


def fingerprint(paths):
    digest = hashlib.sha256()
    for path in paths:
        digest.update(path.encode() + b"\0")
        digest.update((ROOT / path).read_bytes())
    return digest.hexdigest()


def summarize(report, model):
    results = {}
    for engine in ENGINES:
        for dataset in SETS:
            name = f"{engine}/{dataset}"
            result = report[name]
            results[name] = {
                **{key: result[key] for key in ("notices", "exact", "harmful")},
                "fields": {field: {key: result["fields"][field][key] for key in COUNTS} for field in FIELDS},
            }
    return {
        "modelVersion": model["version"],
        "training": {key: model["training"][key] for key in ("notices", "seed", "epochs")},
        "fingerprints": {
            "audience": fingerprint(["ml-service/audience-model.json", "ml-service/audience.py"]),
            "legacy": fingerprint(["ml-service/model.json", "ml-service/loan-model.json", "ml-service/model.py"]),
            "evaluation": fingerprint(["ml-service/evaluate.py", "ml-service/eval_dev.json",
                                       "ml-service/eval_demo.json", "ml-service/eval_notices.json"]),
        },
        "results": results,
    }


def main():
    with tempfile.TemporaryDirectory() as directory:
        report_path = Path(directory) / "report.json"
        subprocess.run([sys.executable, str(ROOT / "ml-service/evaluate.py"), "--engine", "both",
                        "--sets", ",".join(SETS), "--json", str(report_path)],
                       cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
        report = json.loads(report_path.read_text())
    model = json.loads((ROOT / "ml-service/audience-model.json").read_text())
    output = ROOT / "backend/src/main/resources/ai-evaluation.json"
    output.write_text(json.dumps(summarize(report, model), indent=2) + "\n")
    print(f"Dashboard summary saved to {output}")


if __name__ == "__main__":
    main()
