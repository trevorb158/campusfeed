"""Train the mention network and the sentence network. Pure Python 3, fixed seeds, no dependencies.

    python3 ml-service/train_audience.py                # about 6-10 minutes on one core per network
    python3 ml-service/train_audience.py --notices 6000 # quick experiment

Writes ml-service/audience-model.json. The two networks are trained in parallel processes when the
platform supports fork. Synthetic validation numbers printed here only prove the networks learned
the generator's language; judge real quality with evaluate.py on the eval_*.json files.
"""
import argparse
import json
import math
import multiprocessing
import random
import sys
import time
from pathlib import Path

import audience
import corpus

ROOT = Path(__file__).resolve().parent
TRIGGERS = frozenset("""hostel hostels residents resident residence residing campus accommodation dormitory dormitories boarders
scholars commute commuting commuters outside off home rent renting rented lodging heslb loan loans sponsored sponsorship
funded funding fund private privately government self fees fee female male girls boys women men ladies gentlemen girl boy
woman man paid pay own ministry""".split())


def build_examples(notices, seed):
    """Run the real analysis code over generated notices and attach gold labels."""
    rng = random.Random(seed)
    mention_examples, sentence_examples = [], []
    for notice in corpus.generate(rng, notices):
        sentences = [(audience.Sentence(text, is_title), gold) for text, is_title, gold in notice]
        for index, (sentence, gold) in enumerate(sentences):
            doc_all = any(s.has_all for i, (s, _) in enumerate(sentences) if i != index)
            for mention in sentence.mentions:
                label = 1.0 if mention.value in gold[mention.field] else 0.0
                mention_examples.append((audience.mention_features(sentence, mention, doc_all), [label]))
            labels = [1.0 if value in gold[field] else 0.0
                      for field, value in (item.split(":") for item in audience.SENTENCE_LABELS)]
            keep = any(labels) or any(token in TRIGGERS for token in sentence.tokens) or rng.random() < 0.3
            if keep and sentence.tokens:
                sentence_examples.append((audience.sentence_features(sentence, doc_all), labels))
    return mention_examples, sentence_examples


def make_vocabulary(examples, min_count):
    counts = {}
    for feats, _ in examples:
        for name in feats:
            counts[name] = counts.get(name, 0) + 1
    names = sorted(name for name, n in counts.items() if n >= min_count)
    return {name: i for i, name in enumerate(names)}


def vectorize(examples, vocabulary):
    out = []
    for feats, labels in examples:
        pairs = [(vocabulary[name], value) for name, value in feats.items() if name in vocabulary]
        out.append((pairs, labels))
    return out


def sigmoid(x):
    return audience._sigmoid(x)


def train_network(data, vocabulary, hidden, outputs, epochs, rate0, seed, dropout, label):
    rng = random.Random(seed)
    size = len(vocabulary)
    weights = [[rng.uniform(-0.05, 0.05) for _ in range(hidden)] for _ in range(size)]
    bias = [0.0] * hidden
    out_weights = [[rng.uniform(-0.1, 0.1) for _ in range(hidden)] for _ in range(outputs)]
    out_bias = [-1.0] * outputs
    started = time.time()
    for epoch in range(epochs):
        rng.shuffle(data)
        rate = rate0 / (1 + 0.12 * epoch)
        loss = 0.0
        for pairs, labels in data:
            if dropout:
                pairs = [p for p in pairs if rng.random() >= dropout] or pairs
            pre = bias
            for index, value in pairs:
                pre = [p + value * w for p, w in zip(pre, weights[index])]
            h = [math.tanh(p) for p in pre]
            dh = [0.0] * hidden
            for k in range(outputs):
                row = out_weights[k]
                p = sigmoid(out_bias[k] + sum(w * x for w, x in zip(row, h)))
                error = p - labels[k]
                loss -= math.log(max(p if labels[k] else 1 - p, 1e-9))
                dh = [d + error * w for d, w in zip(dh, row)]
                out_weights[k] = [w - rate * error * x for w, x in zip(row, h)]
                out_bias[k] -= rate * error
            delta = [d * (1 - x * x) for d, x in zip(dh, h)]
            bias = [b - rate * d for b, d in zip(bias, delta)]
            for index, value in pairs:
                scaled = rate * value
                weights[index] = [w - scaled * d for w, d in zip(weights[index], delta)]
        print(f"[{label}] epoch {epoch + 1}/{epochs} loss/example {loss / len(data):.4f} "
              f"({time.time() - started:.0f}s)", flush=True)
    return {"vocabulary": vocabulary, "weights": weights, "bias": bias,
            "out_weights": out_weights, "out_bias": out_bias}


def rounded(net, digits=4):
    return {"vocabulary": net["vocabulary"],
            "weights": [[round(w, digits) for w in row] for row in net["weights"]],
            "bias": [round(b, digits) for b in net["bias"]],
            "out_weights": [[round(w, digits) for w in row] for row in net["out_weights"]],
            "out_bias": [round(b, digits) for b in net["out_bias"]]}


JOBS = {}


def run_job(name):
    job = JOBS[name]
    return name, train_network(job["data"], job["vocabulary"], job["hidden"], job["outputs"], job["epochs"],
                               job["rate"], job["seed"], job["dropout"], name)


def validate(net, examples, names):
    """Per-output precision / recall at 0.5 on held-out synthetic notices."""
    stats = [[0, 0, 0] for _ in names]      # true positives, predicted, actual
    for feats, labels in examples:
        out = audience.output_layer(net, audience.hidden_layer(net, feats))
        for k, (p, y) in enumerate(zip(out, labels)):
            stats[k][1] += p >= 0.5
            stats[k][2] += y >= 0.5
            stats[k][0] += p >= 0.5 and y >= 0.5
    report = {}
    for name, (tp, predicted, actual) in zip(names, stats):
        report[name] = {"precision": round(tp / predicted, 3) if predicted else None,
                        "recall": round(tp / actual, 3) if actual else None, "examples": actual}
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--notices", type=int, default=24000)
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--epochs", type=int, default=14)
    parser.add_argument("--output", default=str(ROOT / "audience-model.json"))
    parser.add_argument("--sequential", action="store_true")
    args = parser.parse_args()

    print("generating notices...", flush=True)
    mention_all, sentence_all = build_examples(args.notices, args.seed)
    check_mention, check_sentence = build_examples(max(args.notices // 12, 500), args.seed + 7919)
    print(f"{len(mention_all)} mention examples, {len(sentence_all)} sentence examples", flush=True)
    mention_vocab = make_vocabulary(mention_all, 2)
    sentence_vocab = make_vocabulary(sentence_all, 3)
    print(f"vocabulary: mention {len(mention_vocab)}, sentence {len(sentence_vocab)}", flush=True)
    JOBS["mention"] = {"data": vectorize(mention_all, mention_vocab), "vocabulary": mention_vocab, "hidden": 24,
                       "outputs": 1, "epochs": args.epochs, "rate": 0.05, "seed": args.seed, "dropout": 0.08}
    JOBS["sentence"] = {"data": vectorize(sentence_all, sentence_vocab), "vocabulary": sentence_vocab, "hidden": 32,
                        "outputs": len(audience.SENTENCE_LABELS), "epochs": args.epochs, "rate": 0.05,
                        "seed": args.seed + 1, "dropout": 0.08}
    try:
        context = multiprocessing.get_context("fork")
    except ValueError:
        context = None
    if context and not args.sequential:
        with context.Pool(2) as pool:
            trained = dict(pool.map(run_job, ["mention", "sentence"]))
    else:
        trained = dict(run_job(name) for name in ("mention", "sentence"))
    model = {"version": 2, "mention": rounded(trained["mention"]), "sentence": rounded(trained["sentence"]),
             "thresholds": dict(audience.DEFAULT_THRESHOLDS)}
    model["evaluation"] = {
        "kind": "synthetic validation notices from the same generator; run evaluate.py for realistic notices",
        "mention": validate(model["mention"], check_mention, ["is_audience"]),
        "sentence": validate(model["sentence"], check_sentence, list(audience.SENTENCE_LABELS)),
    }
    model["training"] = {"notices": args.notices, "seed": args.seed, "epochs": args.epochs}
    Path(args.output).write_text(json.dumps(model, separators=(",", ":")))
    print(json.dumps(model["evaluation"], indent=1))
    print("wrote", args.output, f"({Path(args.output).stat().st_size / 1e6:.2f} MB)")


if __name__ == "__main__":
    sys.exit(main())
