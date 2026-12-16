# Reviewing real college notices

The local evaluator measures the current model and automatic routing against labels supplied by a reviewer. It does not train the model or read student accounts.

## Prepare the set

1. Obtain permission to use the announcements. Remove names, contact details, student numbers and other identifying details before saving them.
2. Copy `documentation/templates/reviewed-notices.example.json` to `local-evaluation/notices.json`. Replace the illustrative notices with approved, de-identified notices.
3. Have a reviewer label each intended audience from the original announcement. Use `null` for an unrestricted field. If the notice requires alternatives or exclusions that the current fields cannot represent, keep it out of this single-audience evaluation and record that limitation separately.
4. Set the three attestations to `true` only after the corresponding checks have been completed. Keep this evaluation set separate from training examples.

Department codes are ICT, EE, BUS, MECH and CIVIL. Study targets use `level:L4`, `level:L5`, `level:L6`, `level:L7-1`, `level:L7-2`, `level:L8`, `category:VETA`, `category:DIPLOMA` or `category:DEGREE`. Residence uses HOSTEL or NON_HOSTEL. Funding uses HESLB, PRIVATE or GOVERNMENT_SPONSORED. Gender uses MALE or FEMALE.

## Evaluate locally

From the project root

```bash
mkdir -p local-evaluation
cp documentation/templates/reviewed-notices.example.json local-evaluation/notices.json
```

After preparing and reviewing the notices, run

```bash
python3 ml-service/evaluate_reviewed.py \
  --input local-evaluation/notices.json \
  --output local-evaluation/summary.json
```

The summary contains counts, model version and a fingerprint. It contains no notice titles, bodies or student records. The input and output stay under the ignored `local-evaluation/` directory. Keep the input in approved local storage and do not commit it.

## Show the summary to staff

Before starting the backend, set the path to the aggregate summary in the same terminal

```bash
export CAMPUSFEED_REVIEWED_EVALUATION="$PWD/local-evaluation/summary.json"
./scripts/run-backend.sh
```

Open **AI evaluation** in the staff workspace and select **Reviewed notices**. The option appears when a summary is configured. Restart the backend after replacing the summary. Unset the variable to return to the built-in sets.

The report is a snapshot. Regenerate it after changing the model or routing code. Small or selectively collected sets can give misleading results. Check incorrect automatic routes and review rates alongside precision and recall before using the system with real notices.
