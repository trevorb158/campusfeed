"""Mention-based audience suggestions for staff notices (pure Python 3, no dependencies).

The older whole-notice classifier (model.py) cannot tell which audience word a sentence is
about, so "the ICT lab is closed", "this is not for ICT students" and "ICT and Business
students" all looked alike. This engine keeps the decision with small neural networks but
gives them a much better question to answer:

1. The notice is split into sentences (the title counts as the first sentence).
2. A finder marks *mentions* of departments and study groups (levels and VETA / diploma /
   degree) with alias tables. A mention is only a candidate: naming ICT does not make a notice
   *for* ICT students. Level spellings such as "Level Four", "L4" and "NTA 4" are normalized.
3. The *mention network* reads the words around each mention and returns the probability that the
   mention names the intended audience rather than a place, host, topic, prerequisite,
   exclusion or piece of history.
4. The *sentence network* reads each sentence and returns, for each residence, funding and gender
   label, the probability that the sentence is addressed to that group.
5. The aggregator combines sentences. Two different values for one field, a possible second
   audience, or an ambiguous level ("Level 7") produce no suggestion. A missing suggestion is
   always safe: staff choose the audience manually.

Staff still review every suggestion and the backend alone decides who receives a notice. This
module never reads student records and never infers any student's funding status.
"""
import json
import math
import re
from pathlib import Path

FIELDS = ("department", "studyTarget", "residence", "loanStatus", "gender")
SENTENCE_LABELS = ("residence:HOSTEL", "residence:NON_HOSTEL",
                   "loanStatus:HESLB", "loanStatus:PRIVATE", "loanStatus:GOVERNMENT_SPONSORED",
                   "gender:MALE", "gender:FEMALE")
CATEGORY_OF_LEVEL = {"L4": "DIPLOMA", "L5": "DIPLOMA", "L6": "DIPLOMA",
                     "L7-1": "DEGREE", "L7-2": "DEGREE", "L8": "DEGREE"}
DEFAULT_THRESHOLDS = {"suggest": 0.7, "conflict": 0.35}
MODEL_PATH = Path(__file__).with_name("audience-model.json")

# --------------------------------------------------------------------------- text preparation

_ABBREVIATIONS = re.compile(r"\b(?:Mr|Mrs|Ms|Dr|Prof|St|Eng|Rev|No|vs|etc)\.|\b(?:e\.g|i\.e|a\.m|p\.m)\.", re.I)
_CONTRACTIONS = (("can't", "cannot"), ("won't", "will not"), ("shan't", "shall not"))


def clean(text):
    """Normalize typography so that regular expressions see plain ASCII punctuation."""
    for old, new in (("\u2018", "'"), ("\u2019", "'"), ("\u201c", '"'), ("\u201d", '"'),
                     ("\u2013", "-"), ("\u2014", " - "), ("\u00a0", " "), ("\t", " ")):
        text = text.replace(old, new)
    for old, new in _CONTRACTIONS:
        text = re.sub(re.escape(old), new, text, flags=re.I)
    text = re.sub(r"\b(\w+)n't\b", r"\1 not", text)
    text = re.sub(r"(?<=[A-Za-z])'s\b", "", text)          # possessives: women's -> women
    text = re.sub(r"(?<=s)'(?=\W|$)", "", text)            # girls' -> girls
    return text


def split_sentences(text):
    """Split on sentence-ending punctuation and line breaks, keeping common abbreviations whole."""
    protected = _ABBREVIATIONS.sub(lambda match: match.group(0).replace(".", "\u0001"), text)
    parts = re.split(r"(?<=[.!?])\s+|\n+", protected)
    return [part.replace("\u0001", ".").strip() for part in parts if part and part.strip()]


# --------------------------------------------------------------------------- mention finder

_LEVEL = re.compile(r"""
    (?<![A-Za-z0-9])
    (?:(?:nta|levels?|lvl)\s*(?:level\s*)?|l(?=\d))
    (?:
        (?P<seven>7|seven)(?:\s*[-./]\s*(?P<sub>[12])|\s+(?P<subw>one|two)\b)
      | (?P<bare7>7|seven)\b
      | (?P<n>4|5|6|8|four|five|six|eight)\b
    )
    (?P<more>(?:\s*(?:,|&|\band\b|\bor\b|\bto\b|-|/)\s*(?:levels?\s*|nta\s*|lvl\s*)?
        (?:[4-8](?:\s*[-./]\s*[12])?|four|five|six|seven|eight)\b)*)
""", re.I | re.X)
_LEVEL_VALUE = {"4": "L4", "four": "L4", "5": "L5", "five": "L5", "6": "L6", "six": "L6", "8": "L8", "eight": "L8"}
_CATEGORY = re.compile(r"\b(veta|diplomas?|degrees?)\b", re.I)
_CATEGORY_VALUE = {"veta": "VETA", "diploma": "DIPLOMA", "diplomas": "DIPLOMA", "degree": "DEGREE", "degrees": "DEGREE"}
_DEPARTMENTS = (
    ("ICT", re.compile(r"\bict\b|\binformation\s+(?:and\s+)?communications?\s+technology\b"
                       r"|\binformation\s+technology\b|\bcomputing\b", re.I)),
    ("EE", re.compile(r"(?-i:\bEE\b)|\belectrical(?:\s+(?:and\s+electronics?\s+)?engineering)?\b", re.I)),
    ("BUS", re.compile(r"(?-i:\bBUS\b)|\bbusiness(?:\s+and\s+accounting)?\b|\baccounting\b", re.I)),
    ("MECH", re.compile(r"\bmech\b|\bmechanical(?:\s+engineering)?\b", re.I)),
    ("CIVIL", re.compile(r"\bcivil(?:\s+and\s+building)?(?:\s+engineering)?\b|\bbuilding\s+engineering\b", re.I)),
)
_ALL_STUDENTS = re.compile(r"\b(?:all|every|each|any)\s+(?:the\s+)?(?:college\s+)?students?\b"
                           r"|\beveryone\b(?!\s+(?:else|in|who|living|staying|from))"
                           r"|\bopen\s+to\s+(?:all|everyone|every)\b|\ball\s+are\s+welcome\b", re.I)
_TOKEN = re.compile(r"[A-Za-z]+|\d+|[^\sA-Za-z\d]")
PLACEHOLDER = {"department": "<dept>", "level": "<level>", "category": "<cat>"}


class Mention:
    __slots__ = ("field", "value", "start", "end", "surface", "slot")

    def __init__(self, field, value, start, end, surface):
        self.field, self.value, self.start, self.end, self.surface = field, value, start, end, surface
        self.slot = -1          # index of its placeholder in Sentence.tokens


def find_mentions(text):
    """Return non-overlapping department and study-group mentions, ordered by position."""
    found = []
    for match in _LEVEL.finditer(text):
        if match.group("more").strip():
            value = "level:MULTI"
        elif match.group("seven"):
            sub = match.group("sub") or {"one": "1", "two": "2"}[match.group("subw").lower()]
            value = "level:L7-" + sub
        elif match.group("bare7"):
            value = "level:L7?"
        else:
            value = "level:" + _LEVEL_VALUE[match.group("n").lower()]
        found.append(Mention("studyTarget", value, match.start(), match.end(), match.group(0)))
    for match in _CATEGORY.finditer(text):
        found.append(Mention("studyTarget", "category:" + _CATEGORY_VALUE[match.group(1).lower()],
                             match.start(), match.end(), match.group(0)))
    for code, pattern in _DEPARTMENTS:
        for match in pattern.finditer(text):
            found.append(Mention("department", code, match.start(), match.end(), match.group(0)))
    found.sort(key=lambda m: (m.start, -(m.end - m.start)))
    accepted = []
    for mention in found:
        if not accepted or mention.start >= accepted[-1].end:
            accepted.append(mention)
    return accepted


# --------------------------------------------------------------------------- word classes

def _words(text):
    return frozenset(text.split())


# Small lexicon so that an unseen word still tells the network what kind of word it is.
WORD_CLASSES = {
    "AUD": _words("students student trainees trainee learners learner candidates candidate class classes cohort "
                  "residents resident beneficiaries beneficiary recipients scholars boarders freshers graduands "
                  "participants members people holders"),
    "INVITE": _words("invited invite invites welcome encouraged reminded remind reminds requested request requests "
                     "advised advise advises asked urged urge notified informed eligible expected required "
                     "obliged must should shall kindly please"),
    "NEG": _words("not no except excluding exclude excludes excluded besides apart exempt exempted exemption other "
                  "others without neither nor unless never cannot nobody none unaffected"),
    "ALL": _words("all everyone everybody every each anyone any whole entire"),
    "PLACE": _words("lab labs laboratory laboratories workshop workshops office offices block blocks room rooms hall "
                    "halls building buildings store stores centre center helpdesk desk library theatre theater annex "
                    "floor wing studio ground gate canteen cafeteria shop site yard court area compound campus"),
    "PEOPLE": _words("staff lecturers lecturer teachers officials official chairman chairperson principal parents "
                     "visitors guests sponsors alumni donors technicians instructors employees administrators "
                     "delegation representatives speaker speakers dean registrar warden matron counsellor "
                     "counselor head heads secretary officer officers"),
    "HIST": _words("last previous past former earlier ago old archived results result reports report records "
                   "history"),
    "PREREQ": _words("prerequisite prerequisites requirement requirements qualification qualified pass passed "
                     "passing entry admission"),
    "HOST": _words("host hosts hosted hosting organise organises organised organize organizes organized launched "
                   "launches won wins donated donation congratulates congratulate thanks thanked visited visit "
                   "visits praised judged judge announced announces introduced opened opens built"),
    "ORG": _words("department dept faculty school board committee council unit section team club union "
                  "association agency company companies"),
    "THING": _words("policy policies system systems network email wifi internet software equipment machine machines "
                    "tools tool computers computer desktops laptops servers server projector printers printer "
                    "books textbooks notes curriculum syllabus module course courses"),
}
CLASS_OF = {}
for _name, _members in WORD_CLASSES.items():
    for _word in _members:
        CLASS_OF.setdefault(_word, _name)


# --------------------------------------------------------------------------- sentences and features

class Sentence:
    __slots__ = ("text", "tokens", "mentions", "is_title", "has_all", "raw")

    def __init__(self, text, is_title):
        self.raw = text
        self.is_title = is_title
        text = clean(text)
        self.text = text
        self.has_all = bool(_ALL_STUDENTS.search(text))
        self.mentions = find_mentions(text)
        tokens = []
        pieces = [(m.start, m.end, m) for m in self.mentions]
        position = 0
        for start, end, mention in pieces:
            tokens.extend(w.lower() for w in _TOKEN.findall(text[position:start]))
            mention.slot = len(tokens)
            kind = "level" if mention.value.startswith("level:") else "category" if mention.field == "studyTarget" else "department"
            tokens.append(PLACEHOLDER[kind])
            position = end
        tokens.extend(w.lower() for w in _TOKEN.findall(text[position:]))
        self.tokens = tokens


def analyze(title, body):
    """Turn a notice into sentences (title first) with mentions located."""
    sentences = []
    if title and title.strip():
        sentences.append(Sentence(title.strip(), True))
    for part in split_sentences(body or ""):
        sentences.append(Sentence(part, False))
    return sentences


def _doc_all(sentences, index):
    return any(s.has_all for i, s in enumerate(sentences) if i != index)


def _add_context(feats, prefix, words, limit, weights):
    for k, word in enumerate(words[:limit]):
        feats[f"{prefix}{k + 1}={word}"] = weights[min(k, len(weights) - 1)]
        cls = CLASS_OF.get(word)
        if cls and k < 3:
            feats[f"c{prefix}{k + 1}={cls}"] = 0.8


def mention_features(sentence, mention, doc_all):
    """Sparse features describing the words around one mention (the mention itself is hidden)."""
    tokens, slot = sentence.tokens, mention.slot
    left = tokens[:slot][::-1]
    right = tokens[slot + 1:]
    feats = {"T=" + mention.field: 1.0, "S=" + re.sub(r"\W+", "_", mention.surface.lower()): 1.0}
    if mention.field == "studyTarget":
        feats["V=" + mention.value.split(":")[0] + ("_ambiguous" if mention.value.endswith(("?", "MULTI")) else "")] = 1.0
    if len(mention.surface) > 1 and mention.surface.isupper():
        feats["CAPS"] = 0.6
    _add_context(feats, "L", left, 4, (1.0, 1.0, 0.7, 0.7))
    _add_context(feats, "R", right, 4, (1.0, 1.0, 0.7, 0.7))
    for word in left[4:10]:
        feats["LW=" + word] = 0.35
    for word in right[4:10]:
        feats["RW=" + word] = 0.35
    if len(left) >= 2:
        feats[f"LL={left[1]}_{left[0]}"] = 0.8
    if len(right) >= 2:
        feats[f"RR={right[0]}_{right[1]}"] = 0.8
    if left and right:
        feats[f"LR={left[0]}_{right[0]}"] = 0.6
    if not left:
        feats["START"] = 0.8
    if not right or right[0] in ".!?":
        feats["END"] = 0.5
    if sentence.is_title:
        feats["TITLE"] = 0.6
    if sentence.has_all:
        feats["SENT_ALL"] = 0.8
    if doc_all:
        feats["DOC_ALL"] = 0.8
    seen = set()
    for word in tokens:
        cls = CLASS_OF.get(word)
        if cls and cls not in seen:
            seen.add(cls)
            feats["sc=" + cls] = 0.3
    near = [CLASS_OF.get(w) for w in left[:5] + right[:5]]
    if "NEG" in near:
        feats["NEG_NEAR"] = 0.9
    count = len(sentence.mentions)
    feats["N=" + ("1" if count == 1 else "2" if count == 2 else "3+")] = 0.5
    return feats


def sentence_features(sentence, doc_all):
    """Sparse unigram, bigram and word-class features for one sentence (audience mentions hidden)."""
    tokens = [t for t in sentence.tokens if t not in ".,;:!?\"()[]"]
    counts = {}
    for token in tokens:
        counts["w=" + token] = counts.get("w=" + token, 0) + 1
    for a, b in zip(tokens, tokens[1:]):
        counts[f"b={a}_{b}"] = counts.get(f"b={a}_{b}", 0) + 1
    values = {name: 1 + math.log(n) for name, n in counts.items()}
    norm = math.sqrt(sum(v * v for v in values.values())) or 1.0
    feats = {name: v / norm for name, v in values.items()}
    for cls in {CLASS_OF[t] for t in tokens if t in CLASS_OF}:
        feats["sc=" + cls] = 0.4
    if sentence.is_title:
        feats["TITLE"] = 0.5
    if sentence.has_all:
        feats["SENT_ALL"] = 0.6
    if doc_all:
        feats["DOC_ALL"] = 0.6
    return feats


# --------------------------------------------------------------------------- neural networks

def _sigmoid(x):
    if x >= 0:
        return 1.0 / (1.0 + math.exp(-x))
    e = math.exp(x)
    return e / (1.0 + e)


def hidden_layer(net, feats):
    vocabulary, weights = net["vocabulary"], net["weights"]
    pre = list(net["bias"])
    for name, value in feats.items():
        index = vocabulary.get(name)
        if index is not None:
            pre = [p + value * w for p, w in zip(pre, weights[index])]
    return [math.tanh(p) for p in pre]


def output_layer(net, hidden):
    return [_sigmoid(b + sum(w * h for w, h in zip(row, hidden)))
            for row, b in zip(net["out_weights"], net["out_bias"])]


def load_model(path=MODEL_PATH):
    return json.loads(Path(path).read_text())


# --------------------------------------------------------------------------- aggregation

def _consistent(a, b):
    """Two study-group values can describe one audience when one is the category of the other level."""
    if a == b:
        return True
    for level, category in ((a, b), (b, a)):
        if level.startswith("level:") and category.startswith("category:"):
            return CATEGORY_OF_LEVEL.get(level[6:]) == category[9:]
    return False


def _brief(sentence):
    text = re.sub(r"\s+", " ", sentence.raw).strip()
    return text if len(text) <= 160 else text[:157].rstrip() + "..."


def _empty(note=None):
    result = {"value": None, "confidence": None}
    if note:
        result["note"] = note
    return result


def _pick(candidates, thresholds, plural_note, consistent=lambda a, b: a == b, specific=None):
    """candidates: list of (value, probability, sentence). Returns the suggestion for one field."""
    suggest, conflict = thresholds["suggest"], thresholds["conflict"]
    live = [c for c in candidates if c[1] >= conflict]
    strong = [c for c in live if c[1] >= suggest]
    if not strong:
        return _empty()
    values = {c[0] for c in live}
    if any(v.endswith(("?", "MULTI")) for v in values):
        return _empty("The text names a level range or an unclear level, so choose the study group manually.")
    for a in values:
        for b in values:
            if not consistent(a, b):
                return _empty(plural_note)
    best = max(strong, key=lambda c: (specific(c[0]) if specific else 0, c[1]))
    top = max((c for c in strong if c[0] == best[0]), key=lambda c: c[1])
    return {"value": best[0], "confidence": round(top[1], 3), "evidence": _brief(top[2])}


def suggest(model, title, body, thresholds=None, genders=True):
    """Suggest audience fields for a notice. Every field is {value, confidence, evidence?, note?}."""
    thresholds = thresholds or model.get("thresholds") or DEFAULT_THRESHOLDS
    sentences = analyze(title, body)
    candidates = {field: [] for field in FIELDS}
    for index, sentence in enumerate(sentences):
        doc_all = _doc_all(sentences, index)
        for mention in sentence.mentions:
            hidden = hidden_layer(model["mention"], mention_features(sentence, mention, doc_all))
            probability = output_layer(model["mention"], hidden)[0]
            candidates[mention.field].append((mention.value, probability, sentence))
        if sentence.tokens:
            hidden = hidden_layer(model["sentence"], sentence_features(sentence, doc_all))
            for label, probability in zip(SENTENCE_LABELS, output_layer(model["sentence"], hidden)):
                field, value = label.split(":")
                candidates[field].append((value, probability, sentence))
    result = {
        "department": _pick(candidates["department"], thresholds,
                            "Several departments are named, so choose the department manually."),
        "studyTarget": _pick(candidates["studyTarget"], thresholds,
                             "Several study groups are named, so choose the study group manually.",
                             _consistent, lambda v: 1 if v.startswith("level:") else 0),
        "residence": _pick(candidates["residence"], thresholds,
                           "Both hostel and non-hostel students are mentioned, so choose the residence manually."),
        "loanStatus": _pick(candidates["loanStatus"], thresholds,
                            "Several funding groups are named, so choose the funding status manually."),
    }
    if genders:
        result["gender"] = _pick(candidates["gender"], thresholds,
                                 "Both genders are mentioned, so choose the gender manually.")
    return result
