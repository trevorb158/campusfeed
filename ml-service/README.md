# Neural audience suggestions

The local Python service reads a staff notice and suggests audience restrictions. Staff review the suggestions before applying them. The backend validates the selected labels and staff permissions, and uses stored student profiles to decide who receives a published notice. The model never reads student records or publishes notices.

## Run

From the project root, start the service in a separate terminal.

```bash
python3 ml-service/server.py
```

The default address is `http://127.0.0.1:8090`. Set `ML_HOST` and `ML_PORT` to change the listener and `ML_SERVICE_URL` in the backend to change its address. The service has no authentication of its own and should remain private. `ML_MODEL_PATH` can select a different local model file for testing.

In the staff workspace, enter a title and content and choose **Suggest audience with AI**. Review the model scores and quoted text, then apply any suggestions. Fields without a suggestion remain unchanged. Gender stays a manual selection. Department administrators remain limited to their assigned department.

## How it works

1. `audience.py` splits the title and body into sentences and identifies possible department and study-group mentions. Spellings including “Level Four”, “L4” and “NTA 4” are recognized.
2. A 24-unit feed-forward mention network scores whether each mention describes the intended audience. A 32-unit sentence network scores residence and funding wording. Both use tanh hidden units and sigmoid outputs.
3. The aggregator combines scores. Conflicting or ambiguous values can be withheld for manual selection. Suggested fields include a short excerpt from the notice. A score is a model output and is not a calibrated guarantee.
4. The Spring API checks suggested values against the directory and staff scope. Staff must review and publish explicitly. The feed query enforces the approved restrictions on the server.

The model supports one value per field. It cannot express arbitrary combinations such as “ICT or Business” in a single department field. Staff must review conflicts and unrestricted fields carefully. Funding is self-declared. Synthetic training and small hand-written evaluation sets do not establish accuracy on real campus notices. Collect consented, reviewed examples for a separate real-world evaluation.

## Train and evaluate

Python 3 is sufficient. The full run generates 24,000 synthetic notices and trains two networks for 14 epochs. It can take several minutes. On platforms with fork support the networks train in parallel.

```bash
python3 ml-service/train_audience.py
python3 -m unittest discover -s ml-service -p 'test_*.py'
python3 ml-service/evaluate.py --engine both --sets dev,demo,legacy
```

To experiment without replacing the deployed weights, use `--output /tmp/campusfeed-candidate.json` and pass `--audience-model /tmp/campusfeed-candidate.json` to the evaluator. Add `-v` to inspect errors. The evaluator defaults to development, demo and legacy sets. The reserved holdout is only read when explicitly requested with `--sets holdout` or `--sets all`. Keep it untouched until the final evaluation.

The older `model.json` and `loan-model.json` and their trainers remain available for baseline comparisons. They are not used by the current inference endpoint.

To refresh the staff dashboard after changing models or evaluation examples, run
`python3 scripts/export-ai-evaluation.py` from the project root and restart the backend.
The script evaluates only development, demo and legacy sets and exports aggregate metrics.

## Study for the mentor review

- [3Blue1Brown neural networks](https://www.3blue1brown.com/neural-networks) explains layers and weights.
- [StatQuest video index](https://statquest.org/video_index) includes backpropagation and cross-entropy lessons.

Practice following one notice through mention detection, neural scoring, staff review and backend eligibility checks.
