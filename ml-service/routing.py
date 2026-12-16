"""Conservative publication decisions around the neural audience suggestions."""
import re

import audience

MIN_ROUTE_SCORE = 0.90
ROUTE_FIELDS = ("department", "studyTarget", "residence", "loanStatus", "gender")
_EXCLUSION = re.compile(r"\b(?:except|excluding|exclude|excluded|unless|neither|nor|not|no|never|without|other than|apart from)\b", re.I)
_OR = re.compile(r"\bor\b", re.I)
_QUALIFIED = re.compile(r"\b(?:students?|trainees?|learners?)\s+"
                        r"(?:who|whose|with|without|interested|affected|selected|enrolled|taking|doing)\b", re.I)
_KNOWN_QUALIFIER = re.compile(r"^(?:who\s+(?:live|stay|reside)\s+(?:in|on|outside|off)\b|"
                              r"with\s+(?:an?\s+)?HESLB\s+loans?\b)", re.I)
_ALL_QUALIFIER = re.compile(r"\b(?:all|every|each)\s+(?:the\s+)?(?:college\s+)?students?\s+"
                            r"(?:in|from|on|of|living|staying|at)\b", re.I)
_DIRECT = re.compile(r"\b(?:invited|invites?|welcome|requested|requests?|reminded|remind|"
                     r"should|must|required|expected|advised|urged|attend|report|register|"
                     r"please|kindly|bring|submit|can (?:join|review|ask|share|view|collect|register)|"
                     r"will (?:review|attend|meet|receive|report))\b", re.I)
_GENDER_AUDIENCE = re.compile(r"\b(?:male|female|women|men|girls|boys)\s+(?:students?|trainees?|learners?)\b"
                              r"|\b(?:women|men|girls|boys)\s+(?:are\s+)?(?:invited|requested|should|must)\b", re.I)
_CUES = {
    "residence": re.compile(r"\b(?:hostels?|dormitor(?:y|ies)|boarders?|residents?|day scholars?|"
                            r"off.campus|on.campus|non.hostel|commut(?:e|ers?|ing))\b", re.I),
    "loanStatus": re.compile(r"\b(?:heslb|loans?|sponsored|sponsorship|privately funded|private funding|"
                             r"government funding|self.funded)\b", re.I),
    "gender": re.compile(r"\b(?:male|female|men|women|boys|girls|ladies|gentlemen)\b", re.I),
}


def route(model, title, body):
    """Return a routable suggestion or a reason to keep the notice in drafts."""
    suggestions = audience.suggest(model, title, body, genders=True)
    text = audience.clean(title + ". " + body)
    sentences = audience.analyze(title, body)
    cues = {field: bool(pattern.search(text)) for field, pattern in _CUES.items()}
    for field in ("department", "studyTarget"):
        cues[field] = any(m.field == field for s in sentences for m in s.mentions)
    selected = {field: suggestions[field]["value"] for field in ROUTE_FIELDS
                if suggestions[field]["value"] is not None}

    if _EXCLUSION.search(text):
        return {"ready": False, "reason": "Exclusions need a manual audience review."}
    for match in _QUALIFIED.finditer(text):
        qualifier = text[match.start():].split(None, 1)[1]
        known = _KNOWN_QUALIFIER.match(qualifier)
        resolved = (qualifier.lower().startswith("with ") and selected.get("loanStatus") == "HESLB") or (
            qualifier.lower().startswith("who ") and "residence" in selected and
            bool(_CUES["residence"].search(qualifier.split(".", 1)[0])))
        if not known or not resolved:
            return {"ready": False, "reason": "A qualified student group needs manual review."}
    if not selected and _ALL_QUALIFIER.search(text):
        return {"ready": False, "reason": "The notice may qualify the all-student audience."}
    if any(suggestions[field].get("note") for field in ROUTE_FIELDS):
        return {"ready": False, "reason": "The notice names conflicting or unclear audiences."}
    if any(cues[field] and field not in selected for field in ROUTE_FIELDS):
        return {"ready": False, "reason": "Some audience wording could not be resolved."}
    if any(suggestions[field]["confidence"] < MIN_ROUTE_SCORE for field in selected):
        return {"ready": False, "reason": "The model is uncertain about an audience field."}
    # A mention of a department, venue or group is not itself an instruction to that group.
    for field, value in selected.items():
        def mentions_target(sentence):
            if field in ("department", "studyTarget"):
                for mention in sentence.mentions:
                    if mention.field != field or mention.value != value:
                        continue
                    following = sentence.tokens[mention.slot + 1:mention.slot + 2]
                    if following and audience.CLASS_OF.get(following[0]) in ("PLACE", "ORG", "THING"):
                        continue
                    nearby = sentence.tokens[max(0, mention.slot - 3):mention.slot + 4]
                    if any(audience.CLASS_OF.get(word) == "AUD" for word in nearby):
                        return True
                return False
            if field == "gender":
                return bool(_GENDER_AUDIENCE.search(sentence.text))
            return bool(_CUES[field].search(sentence.text))

        if not any(_DIRECT.search(s.text) and mentions_target(s) for s in sentences):
            return {"ready": False, "reason": "An audience mention needs a manual review."}
    if selected and any(s.has_all and _DIRECT.search(s.text) for s in sentences):
        if not any(s.has_all and _DIRECT.search(s.text) and
                   (any(m.field in selected for m in s.mentions) or
                    any(field in selected and pattern.search(s.text) for field, pattern in _CUES.items()))
                   for s in sentences):
            return {"ready": False, "reason": "The notice may address both all students and a specific group."}
    if len(selected) > 1 and _OR.search(text):
        return {"ready": False, "reason": "Alternative audiences need a manual review."}
    if not selected and not any(s.has_all and _DIRECT.search(s.text) for s in sentences):
        return {"ready": False, "reason": "The notice does not clearly identify an audience or all students."}
    return {"ready": True, "audience": selected, "allStudents": not selected}
