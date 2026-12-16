"""Synthetic, annotated campus notices for training the audience networks (training only).

Every generated sentence carries `gold`: for each field, the set of values the sentence is
*addressed to*. An audience word inside an exclusion ("except Level 4"), a place ("ICT lab"), a
host ("the ICT department will host"), a topic, a prerequisite or an item of history is NOT addressed
to anyone, so it gets an empty set. Two different values for one field in one sentence are both
kept: the aggregator treats that as "no single audience" and abstains.

The text is built from small components so that the same audience can be phrased in many ways.
It is still synthetic: it teaches the networks the *structure* of targeting language, and real
campus notices must be used to evaluate it (see evaluate.py and the eval_*.json files).
"""
import random
import re

from audience import find_mentions

EMPTY = ("department", "studyTarget", "residence", "loanStatus", "gender")


class Sent:
    __slots__ = ("text", "gold", "kind")

    def __init__(self, text, gold=None, kind=""):
        self.text = text
        self.gold = {field: set() for field in EMPTY}
        for field, values in (gold or {}).items():
            self.gold[field] = set(values)
        self.kind = kind


# --------------------------------------------------------------------------- vocabulary banks

DEPT_NAMES = {
    "ICT": ["ICT", "ICT", "ICT", "Information and Communication Technology", "computing", "Information Technology"],
    "EE": ["Electrical Engineering", "Electrical Engineering", "electrical", "EE", "Electrical"],
    "BUS": ["Business and Accounting", "Business", "business", "Accounting", "BUS", "Business and Accounting"],
    "MECH": ["Mechanical Engineering", "Mechanical", "mechanical", "MECH", "Mechanical Engineering"],
    "CIVIL": ["Civil and Building Engineering", "Civil Engineering", "Civil", "civil", "Civil and Building Engineering"],
}
LEVEL_NAMES = {
    "L4": ["Level 4", "Level 4", "level 4", "Level Four", "L4", "NTA 4", "NTA Level 4", "NTA level four"],
    "L5": ["Level 5", "Level 5", "level 5", "Level Five", "L5", "NTA 5", "NTA Level 5", "NTA level five"],
    "L6": ["Level 6", "Level 6", "level 6", "Level Six", "L6", "NTA 6", "NTA Level 6", "NTA level six"],
    "L7-1": ["Level 7-1", "Level 7-1", "L7-1", "NTA 7-1", "Level 7.1", "level seven one", "NTA Level 7-1"],
    "L7-2": ["Level 7-2", "Level 7-2", "L7-2", "NTA 7-2", "Level 7.2", "level seven two", "NTA Level 7-2"],
    "L8": ["Level 8", "Level 8", "level 8", "Level Eight", "L8", "NTA 8", "NTA Level 8", "NTA level eight"],
}
CATEGORY_NAMES = {"VETA": ["VETA", "VETA", "VETA"], "DIPLOMA": ["diploma", "diploma", "Diploma"],
                  "DEGREE": ["degree", "degree", "Degree"]}
CATEGORY_POST = {
    "VETA": ["on the VETA programme", "in the VETA programme", "enrolled in VETA courses", "doing VETA courses"],
    "DIPLOMA": ["on the diploma programme", "pursuing a diploma", "enrolled in diploma programmes",
                "studying for a diploma", "in diploma courses"],
    "DEGREE": ["on the degree programme", "pursuing a degree", "enrolled in degree programmes",
               "studying for a degree", "in degree courses"],
}
RESIDENCE = {
    "HOSTEL": {
        "adj": ["hostel", "on-campus", "resident"],
        "post": ["living in the hostels", "staying in the college hostels", "who live in the hostels",
                 "lodging in the hostels", "residing in the hostels", "who stay on campus", "who live on campus",
                 "who sleep in the hostels", "staying in college accommodation", "in the college hostels",
                 "who are accommodated in the dormitories"],
        "stand": ["hostel residents", "residents of the college hostels", "boarders", "students in the hostels",
                  "hostel students", "the residents of the hostels", "students living in the dormitories"],
    },
    "NON_HOSTEL": {
        "adj": ["off-campus", "non-resident", "non-hostel", "day"],
        "post": ["living outside the hostels", "who do not stay in the hostels", "who commute from home",
                 "renting rooms in town", "who live off campus", "staying outside the college compound",
                 "not staying in the hostels", "who live at home", "residing outside the college",
                 "who travel to college every day", "living in private rented rooms"],
        "stand": ["day scholars", "off-campus students", "non-resident students", "students who commute",
                  "students living outside the hostels", "commuting students", "non-hostel students",
                  "students who live off campus"],
    },
}
FUNDING = {
    "HESLB": {
        "adj": ["HESLB-funded", "HESLB", "HESLB loan"],
        "post": ["on HESLB loans", "receiving HESLB loans", "funded by HESLB", "who have HESLB loans",
                 "with HESLB loans", "who benefit from HESLB loans", "whose studies are funded by HESLB",
                 "who receive loans from HESLB"],
        "stand": ["HESLB loan beneficiaries", "HESLB loan recipients", "loan beneficiaries from HESLB",
                  "HESLB beneficiaries", "recipients of HESLB loans"],
    },
    "PRIVATE": {
        "adj": ["self-sponsored", "privately sponsored", "self-funded", "privately funded", "fee-paying"],
        "post": ["who pay their own fees", "paying their own fees", "who finance their own studies",
                 "sponsored privately", "who are privately sponsored", "whose fees are paid by their families",
                 "who fund themselves"],
        "stand": ["private students", "self-sponsored students", "privately sponsored students",
                  "students who pay their own fees", "privately funded students"],
    },
    "GOVERNMENT_SPONSORED": {
        "adj": ["government-sponsored", "government sponsored", "government-funded"],
        "post": ["sponsored by the government", "whose fees are paid by the government", "on government sponsorship",
                 "funded by the government", "who have government sponsorship", "supported by the ministry"],
        "stand": ["government sponsored students", "students sponsored by the government",
                  "government-funded students", "students on government sponsorship"],
    },
}
GENDER = {
    "MALE": {"adj": ["male", "male"], "stand": ["male students", "boys", "men", "male trainees", "the boys",
                                                "gentlemen", "male learners"]},
    "FEMALE": {"adj": ["female", "female"], "stand": ["female students", "girls", "women", "female trainees",
                                                      "the girls", "ladies", "female learners"]},
}

EVENTS = ["orientation", "briefing", "meeting", "practical session", "training day", "seminar", "workshop",
          "clinic day", "tutorial", "revision class", "field visit", "career talk", "safety demonstration",
          "examination briefing", "registration exercise", "open forum", "information session", "induction",
          "assessment", "presentation", "quiz", "excursion", "lab session", "study group", "mock examination",
          "consultation", "demonstration", "interview session", "feedback session"]
DOCS = ["forms", "clearance forms", "identity cards", "results", "fee statements", "timetables", "attachment letters",
        "registration slips", "lab manuals", "certificates", "bank details", "contact details", "project proposals",
        "assignments", "logbooks", "receipts", "application letters", "consent forms", "reports", "permits"]
OFFICES = ["registrar's office", "accounts office", "student affairs office", "dean's office", "examinations office",
           "department office", "library", "warden's office", "training office", "student union office",
           "reception", "security office", "sports office", "main hall", "lecture theatre", "computer lab",
           "workshop", "boardroom", "admin block", "records office", "health centre"]
WHEN = ["on Monday", "on Tuesday", "on Wednesday", "on Thursday", "on Friday", "on Saturday", "tomorrow",
        "this week", "next week", "before Friday", "by 5pm on Friday", "on 15 January", "at 10am", "at 2pm on Thursday",
        "by the end of the month", "from Monday", "during the examination period", "as soon as possible",
        "this Saturday", "on 3 February", "by noon", "at 8am", "tomorrow morning", "next Monday", ""]
DAYS = ["Monday", "Tuesday morning", "10am on Friday", "15 January", "the first week of February", "Thursday afternoon",
        "next Wednesday", "the end of the month", "3pm tomorrow"]
PLACES = ["lab", "workshop", "office", "computer room", "drawing room", "classroom block", "store", "seminar room",
          "library annex", "studio", "lecture hall", "reception", "helpdesk", "server room", "block", "centre"]
THINGS = ["projectors", "laptops", "keys", "books", "tools", "lab coats", "calculators", "chairs", "cables",
          "extension cords", "drawing instruments", "uniforms"]
SYSTEMS = ["student portal", "email system", "booking system", "wifi network", "printing system", "attendance system",
           "library catalogue", "online notice board"]
PRIZES = ["regional innovation prize", "national essay prize", "inter-college debate trophy", "science fair award",
          "quiz competition", "football tournament", "design challenge"]
SUBJECTS = ["thermodynamics", "advanced networking", "project management", "circuit analysis", "surveying",
            "accounting principles", "engineering mathematics", "programming", "structural design", "marketing"]
NAMES = ["Mr. Massawe", "Mrs Mushi", "Ms. Kileo", "Dr. Msuya", "Mr Temba", "Mrs. Lyimo", "Prof. Mollel", "Mr. Shayo"]
ACTIONS = ["submit their {DOC}", "report to the {OFFICE}", "check the notice board", "bring their identity cards",
           "confirm their details", "register online", "update their contacts", "clear their balances",
           "collect their {DOC}", "return their {DOC}", "sign the attendance register", "meet the coordinator"]
FACTS = ["the {OFFICE} closes at 4pm", "late submissions will not be accepted", "identity cards must be shown at the gate",
         "the deadline will not be extended", "lectures resume on Monday", "the {EVENT} will start on time",
         "no one will be admitted after the doors close", "attendance will be recorded"]

NEUTRAL = [
    "The inter-class volleyball league starts next week on the sand court.",
    "Cultural day celebrations will include traditional dances, poetry and food stalls.",
    "The reading hall will be repainted and some shelves will move to the annex.",
    "Lost identity cards can be replaced at the security office for a small fee.",
    "Gowns for the graduation ceremony can be hired from the stores until the end of the month.",
    "Please keep your belongings with you and report suspicious people to the guards.",
    "Volunteers are needed for the blood donation drive organised with the regional hospital.",
    "The shuttle to town leaves the main gate every hour from eight in the morning.",
    "The printing shop has new opening hours and now accepts mobile money payments.",
    "A fire drill will take place on Tuesday. Leave the building calmly when the alarm sounds.",
    "A campus cleaning day is planned for Saturday. Gloves and bags will be provided.",
    "Electricity will be cut for two hours while the transformer is serviced.",
    "The bookshop is selling reference books at half price this week.",
    "A guest speaker will talk about starting a small business after college.",
    "Former students will meet in the conference room to discuss mentoring.",
    "Join the charity walk around the campus road to support the children's ward.",
    "Found items are kept at the reception desk and can be claimed with a description.",
    "The college will be closed on Monday because of the public holiday.",
    "A farewell dinner for retiring staff will be held in the dining hall on Friday evening.",
    "Nominations for the student council close on Wednesday at four in the afternoon.",
    "The debate club meets every Thursday in the lecture theatre to practise public speaking.",
    "New members are welcome to join the photography club and borrow cameras.",
    "Please keep noise low near the lecture rooms while examinations are in progress.",
    "Report leaking taps to the maintenance office so water can be saved.",
    "Visitors and parents are invited to the open day to see the workshops and classrooms.",
    "The morning lecture has moved to the large theatre because of repairs.",
    "The campus network password has changed. Visit the help desk to receive it.",
    "Donate old textbooks at the library desk so that others can borrow them.",
    "Plant a tree with the environment club on the hill behind the lecture rooms.",
    "Musicians are invited to perform at the music night in the open air theatre.",
    "The library will stay open until midnight during the examination period.",
    "A bunch of keys was found near the cafeteria. The owner may collect them from the security office.",
    "Registration for the chess tournament closes on Friday. Sign up at the student union office.",
    "The cafeteria has revised its prices for tea, lunch and snacks. The new price list is at the counter.",
    "The college will close for the semester break on 19 December and reopen on 12 January.",
    "A talk on renewable energy will be delivered in the main hall at 2pm.",
    "The sports ground will be closed for maintenance until further notice.",
    "Football trials will be held at the main ground on Saturday. Bring your own boots.",
    "The clinic is open from 8am to 5pm on weekdays and 9am to 1pm on Saturdays.",
    "Anyone who finds a wallet near the gate should hand it to the security office.",
    "Mobile phones must be switched off inside the examination room.",
    "The shuttle bus will not run on Sunday. Plan your travel in advance.",
    "Public transport fares have risen, so please plan your trips carefully.",
    "The college garden needs volunteers to water the plants every morning.",
    "A fundraising concert for the new sports hall will take place on Saturday evening.",
    "Water will be unavailable on Saturday from 8am to 2pm while the tank is cleaned.",
    "The main gate will close at 10pm. Late arrivals must report to the guard room.",
    "The suggestion box near the dining hall is emptied every Friday.",
    "Please return library books before the semester break to avoid fines.",
    "A mobile clinic will visit the college next Tuesday for free health checks.",
    "The student union thanks everyone who took part in the clean-up exercise.",
    "Guests are not allowed in the lecture rooms during examinations.",
    "The college choir is looking for new singers. Auditions are on Thursday.",
    "The swimming pool at the sports centre is open from 4pm to 6pm on weekdays.",
    "The college magazine invites articles and photographs from all students.",
    "Bring a reusable bottle to the next sports day to reduce plastic waste.",
    "A power cut is expected this afternoon because of work on the main line.",
    "The vending machine near the gate now accepts mobile money.",
    "Registration for the sports day relay closes on Wednesday.",
    "A copy of the college rules is available at the reception desk.",
    "Anyone who parks on the grass will be fined by the security office.",
    "The Principal will address the college on Monday morning in the main hall.",
    "Heavy rain is expected this week, so please carry an umbrella.",
    "The chapel will hold a special service on Sunday for the end of the semester.",
]
NEUTRAL_TITLES = ["Sports day", "Library hours", "Graduation rehearsal", "Lost keys", "Fire drill", "Chess tournament",
                  "Guest lecture", "Identity cards", "Semester break", "Cafeteria prices", "Power outage",
                  "Open day", "Cleaning day", "Student council", "Music night", "Clinic hours", "Charity walk",
                  "Public holiday", "Wi-Fi password", "Bookshop sale", "Tree planting", "Blood donation", "Notice",
                  "Campus notice", "Reminder", "Announcement", "Important notice", "College news"]
ALL_STATEMENTS = ["All students are welcome.", "Everyone is invited.", "This notice is for all students.",
                  "Open to all students and staff.", "All students must {ACTION_PLAIN}.",
                  "Every student is encouraged to take part.", "All students are reminded to keep the campus clean.",
                  "Everyone is welcome to attend.", "All students may attend.", "Any student may request a copy.",
                  "Open to everyone.", "All are welcome."]
CLOSINGS = ["Please arrive on time.", "Thank you for your cooperation.", "Contact the office for more details.",
            "Bring your identity card.", "More information is on the notice board.", "Questions can be sent to the secretary.",
            "Regards, Registrar.", "Thank you.", "Management.", "Signed: Dean of Students.", "Late comers will not be admitted.",
            "Parents are also welcome.", "Everyone else may watch from the gallery.", ""]
GREETINGS = ["Dear students,", "Dear all,", "Good morning,", "Greetings,", "Notice:", "NOTICE:", "Attention:", "Please note:",
             "Important:", "Reminder:", "FYI:"]
TOPICS = ["field placement", "examination timetable", "clearance", "orientation", "fee payment", "lab safety",
          "project submission", "career talk", "registration", "attachment forms", "study group", "workshop schedule",
          "results collection", "practical assessment", "bank details", "timetable changes", "seminar", "mock examination",
          "research presentations", "industrial visit", "equipment checks", "identity cards", "tutorial sessions"]


# --------------------------------------------------------------------------- phrase building

def cap(text):
    for i, ch in enumerate(text):
        if ch.isalpha():
            return text[:i] + ch.upper() + text[i + 1:]
    return text


SLOTS = {"EVENT": EVENTS, "DOC": DOCS, "OFFICE": OFFICES, "WHEN": WHEN, "DAY": DAYS, "PLACE": PLACES,
         "THING": THINGS, "SYSTEM": SYSTEMS, "PRIZE": PRIZES, "SUBJECT": SUBJECTS, "NAME": NAMES, "FACT": FACTS}


def fill(rng, template):
    """Replace {EVENT}-style slots. Actions and facts contain slots themselves, so repeat a few times."""
    for _ in range(3):
        template = template.replace("{ACTION}", rng.choice(ACTIONS))
        template = re.sub(r"\{(%s)\}" % "|".join(SLOTS), lambda m: rng.choice(SLOTS[m.group(1)]), template)
    return re.sub(r"\s+([.,;:!?])", r"\1", re.sub(r"\s{2,}", " ", template)).strip()


def study_surface(rng, value):
    kind, name = value.split(":")
    return rng.choice(LEVEL_NAMES[name] if kind == "level" else CATEGORY_NAMES[name])


def audience(rng, parts, plural_head=True):
    """Build a noun phrase naming every part. parts: {field: label}. Returns (phrase, gold)."""
    gold = {}
    pre, post = [], []
    head = rng.choice(["students"] * 6 + ["trainees", "learners", "candidates"])
    stand = None
    order = ["loanStatus", "gender", "studyTarget", "department", "residence"]
    for field in order:
        if field not in parts:
            continue
        label = parts[field]
        if field == "department":
            gold["department"] = {label}
            name = rng.choice(DEPT_NAMES[label])
            if rng.random() < 0.62:
                pre.append(name)
            else:
                post.append(rng.choice(["in the {a} department", "from the {a} department", "of the {a} department",
                                        "in {a}", "from {a}", "studying {a}", "enrolled in {a}"]).format(a=name))
        elif field == "studyTarget":
            gold["studyTarget"] = {label}
            kind, name = label.split(":")
            if kind == "level":
                surface = rng.choice(LEVEL_NAMES[name])
                if rng.random() < 0.7:
                    pre.append(surface)
                else:
                    post.append(rng.choice(["at {a}", "in {a}", "of {a}", "enrolled at {a}"]).format(a=surface))
            elif rng.random() < 0.65:
                pre.append(rng.choice(CATEGORY_NAMES[name]))
            else:
                post.append(rng.choice(CATEGORY_POST[name]))
        elif field == "residence":
            gold["residence"] = {label}
            bank = RESIDENCE[label]
            roll = rng.random()
            if roll < 0.25 and len(parts) == 1:
                stand = rng.choice(bank["stand"])
            elif roll < 0.4:
                pre.append(rng.choice(bank["adj"]))
            else:
                post.append(rng.choice(bank["post"]))
        elif field == "loanStatus":
            gold["loanStatus"] = {label}
            bank = FUNDING[label]
            roll = rng.random()
            if roll < 0.3 and len(parts) == 1:
                stand = rng.choice(bank["stand"])
            elif roll < 0.5:
                pre.append(rng.choice(bank["adj"]))
            else:
                post.append(rng.choice(bank["post"]))
        elif field == "gender":
            gold["gender"] = {label}
            bank = GENDER[label]
            if rng.random() < 0.55 or len(parts) > 1:
                pre.append(rng.choice(bank["adj"]))
            else:
                stand = rng.choice(bank["stand"])
    if stand:                       # a standalone noun phrase such as "day scholars" (single-part audiences only)
        return stand, gold
    tail = ", ".join(post[:-1]) + " and " + post[-1] if len(post) > 1 else (post[0] if post else "")
    phrase = " ".join(pre + [head] + ([tail] if tail else []))
    return re.sub(r"\s{2,}", " ", phrase).strip(), gold


def random_parts(rng, fields=None, count=None):
    """Choose which audience components a targeted sentence names."""
    pool = list(fields or EMPTY)
    weights = {"department": 4, "studyTarget": 4, "residence": 2.2, "loanStatus": 1.6, "gender": 1.2}
    count = count or rng.choices([1, 2, 3], [0.6, 0.3, 0.1])[0]
    chosen = []
    while pool and len(chosen) < count:
        field = rng.choices(pool, [weights[f] for f in pool])[0]
        pool.remove(field)
        chosen.append(field)
    parts = {}
    for field in chosen:
        if field == "department":
            parts[field] = rng.choice(list(DEPT_NAMES))
        elif field == "studyTarget":
            parts[field] = rng.choice(["level:" + l for l in LEVEL_NAMES] * 2 + ["category:" + c for c in CATEGORY_NAMES])
        elif field == "residence":
            parts[field] = rng.choice(list(RESIDENCE))
        elif field == "loanStatus":
            parts[field] = rng.choice(list(FUNDING))
        else:
            parts[field] = rng.choice(list(GENDER))
    return parts


# --------------------------------------------------------------------------- sentence frames

TARGET_FRAMES = [
    "{AUD} must attend the {EVENT} {WHEN}.", "All {aud} should collect their {DOC} from the {OFFICE} {WHEN}.",
    "{AUD} are invited to the {EVENT} {WHEN}.", "{AUD}: please submit your {DOC} to the {OFFICE} {WHEN}.",
    "Attention {aud}! The {EVENT} has been moved to {DAY}.", "This notice is for {aud}. Details are available at the {OFFICE}.",
    "Audience: {aud}.", "The {OFFICE} reminds {aud} to {ACTION} {WHEN}.",
    "We remind {aud} that {FACT}.", "{AUD} who wish to join the {EVENT} should register at the {OFFICE}.",
    "Only {aud} are eligible for the {EVENT}.", "The {EVENT} is reserved for {aud}.",
    "Dear {aud}, please note that {FACT}.", "Calling all {aud}: the {EVENT} starts {WHEN}.",
    "To all {aud}: bring your {DOC} {WHEN}.", "{AUD} are required to bring {DOC} to the {EVENT}.",
    "Please inform {aud} that the {EVENT} will be held in the {OFFICE}.", "{AUD} will be notified by email about the {EVENT}.",
    "Note to {aud}: the {OFFICE} will be open until 6pm {WHEN}.", "The {OFFICE} has released the {DOC} for {aud}.",
    "Registration for {aud} opens {WHEN}.", "{AUD} need to complete the {DOC} before the {EVENT}.",
    "Please remember that {aud} are expected at the {OFFICE} {WHEN}.", "Reminder for {aud}: {FACT}.",
    "Special arrangements have been made for {aud}.", "The {EVENT} for {aud} will start {WHEN}.",
    "{AUD}, kindly confirm your attendance with the {OFFICE}.", "Open to {aud} only.", "Applicable to {aud}.",
    "The timetable for {aud} is now on the notice board.", "{AUD} will sit the {EVENT} in the {OFFICE}.",
    "A {EVENT} has been organised for {aud}.", "{AUD} are advised to {ACTION}.",
    "{AUD} must not leave the {PLACE} unlocked after the {EVENT}.", "{AUD} are not allowed to use phones during the {EVENT}.",
    "{AUD} should {ACTION} {WHEN}.", "It has been decided that {aud} will {ACTION} {WHEN}.",
    "Attendance is compulsory for {aud}.", "{AUD} are expected to {ACTION}.", "The {EVENT} is mandatory for {aud}.",
    "Please note that {aud} will be assessed {WHEN}.", "{AUD} have been allocated seats in the {OFFICE}.",
    "Are you among the {aud}? Then the {EVENT} concerns you.", "{AUD} who missed the {EVENT} must see the coordinator.",
    "The {OFFICE} needs the {DOC} of {aud} {WHEN}.", "Our records show that {aud} have not submitted their {DOC}.",
    "Concerning {aud}: the {EVENT} is postponed to {DAY}.", "{AUD} will be informed of their results {WHEN}.",
    "{AUD} - {EVENT} {WHEN}.", "Message for {aud}: {FACT}.", "Who should come? {AUD}.",
    "{AUD} may now collect their {DOC} from the {OFFICE}.", "Notice to {aud}.",
]
TITLE_FRAMES_AUD = ["{AUD}: {TOPIC}", "{TOPIC} for {aud}", "Notice to {aud}", "ATTENTION {aud}", "For {aud}",
                    "{TOPIC} - {aud}", "{AUD} {TOPIC}", "To {aud}: {TOPIC}", "Important notice for {aud}"]
EXCLUSION_FRAMES = [
    "All students except {aud} should collect their {DOC} from the {OFFICE}.",
    "This notice is not for {aud}; they have been informed separately.",
    "The {EVENT} is open to everyone apart from {aud}.", "{AUD} are exempt from the {EVENT} this term. All other students must attend.",
    "This rule does not apply to {aud}.", "Everyone besides {aud} must update their contact details.",
    "{AUD} do not need to attend the {EVENT}.", "{AUD} are not required to submit {DOC}.",
    "The {EVENT} is open to all but {aud}.", "Not applicable to {aud}.", "This does not concern {aud}.",
    "{AUD} need not apply.", "The inspection covers all rooms except those used by {aud}.",
    "Students other than {aud} should pay the balance {WHEN}.", "Except for {aud}, all students should attend the {EVENT}.",
    "{AUD} have already received their {DOC}; the others should collect theirs {WHEN}.",
    "Please note: {aud} are excluded from this exercise.", "Everyone must attend, excluding {aud}.",
    "{AUD} will not be affected by this change.", "The new rule is for everybody other than {aud}.",
    "Not for {aud}.", "This notice excludes {aud}.", "{AUD} are not eligible for the {EVENT}.",
    "Do not send {aud} to the {OFFICE}; they will be served later.", "{AUD} can ignore this notice.",
    "Whoever is not one of the {aud} must attend the {EVENT}.",
]
VOLUNTEER_FRAMES = [
    "{AUD} may volunteer as guides.", "We need {aud} to help with registration {WHEN}.",
    "{AUD} are invited to assist at the registration desk.", "A few {aud} are needed to usher guests.",
    "{AUD} can help set up the {PLACE} {WHEN}.", "Volunteers from among {aud} should see the coordinator.",
    "{AUD} are especially invited to help with the {EVENT}.", "Student helpers are needed; {aud} are welcome to serve.",
]
MULTI_FRAMES = [
    "{A1} and {A2} should report to the {OFFICE} {WHEN}.", "Both {a1} and {a2} are invited to the {EVENT}.",
    "{A1} or {A2} may register at the {OFFICE}.", "{A1} will attend in the morning while {A2} will attend in the afternoon.",
    "Separate briefings will be held for {a1} and {a2}.", "The {EVENT} is for {a1}, {a2} and {a3}.",
    "Whether you are one of the {a1} or the {a2}, you must attend the {EVENT}.",
    "{A1} and {A2} will share the {PLACE} {WHEN}.", "Please inform {a1} as well as {a2} about the {EVENT}.",
    "{A1}, {A2} and {A3} will have a joint {EVENT}.",
]

DEPT_INCIDENTAL = [
    "The {D} {PLACE} will be closed {WHEN}. All students should use the library.",
    "The {D} {PLACE} has new opening hours. Everyone is welcome to use it under supervision.",
    "The {D} department will host a {EVENT} {WHEN}. All students are invited to attend.",
    "Lecturers from the {D} department will judge the {PRIZE}. Every student is encouraged to take part.",
    "The {D} department has launched a new {SYSTEM}. Please log in with your registration number.",
    "A donation of {THING} to the {D} department was received {WHEN}. The principal thanked the donors.",
    "The {D} block will be repainted {WHEN}; no classes are affected.",
    "Anyone who borrowed {THING} from the {D} store should return them {WHEN}.",
    "The college congratulates the {D} department on winning the {PRIZE}.",
    "A student from {D} won the {PRIZE}. The college congratulates her.",
    "The {D} policy has been updated. All students and staff must read it.",
    "{D} staff will meet in the boardroom {WHEN}.", "Staff of the {D} department are invited to the planning meeting {WHEN}.",
    "Visitors from a {D} company will tour the college {WHEN}.",
    "Please keep quiet near the {D} exam rooms. Examinations are in progress.",
    "The {D} department announces that the new {SYSTEM} is ready for everyone to use.",
    "Equipment from the {D} {PLACE} is available for any student to borrow {WHEN}.",
    "The {D} helpdesk will be open on weekends to assist all students.",
    "Thank you to the {D} department for repairing the {THING}.", "Issued by the {D} department.",
    "Regards, Head of {D} Department.", "From the {D} office.", "Contact the {D} office if you have lost your {DOC}.",
    "The {D} department's annual report is available at the library for any interested student.",
    "A new lecturer has joined the {D} department. She will introduce herself at the staff meeting.",
    "The {D} department newsletter is out. Pick up a copy at the reception.",
    "Visit the {D} {PLACE} to see the exhibition. Everyone is welcome.",
    "The {D} department has repaired the {THING}; thank you for your patience.",
    "{D} equipment must not be removed from the {PLACE} without a signed form.",
    "The {D} department's open day starts at 9am. All students and parents are welcome.",
    "Our guest from the {D} industry will speak to the whole college {WHEN}.",
]
AMBIGUOUS_INCIDENTAL = [
    "Civil servants from the district office will visit the college {WHEN}. Please keep the corridors clear.",
    "Leaders of civil society organisations will give a public talk in the main hall {WHEN}.",
    "A civil engineer from the roads agency will give a public talk to all students {WHEN}.",
    "Business hours for the bookshop are 8am to 4pm, Monday to Saturday.",
    "The business centre near the library now offers binding and lamination services.",
    "A delegation from a business school in Nairobi will tour the library {WHEN}.",
    "Please do not discuss private business in the corridors during lectures.",
    "A mechanical failure in the water pump has caused the interruption. Technicians are working on it.",
    "The clock tower's mechanical parts have been replaced and it now chimes every hour.",
    "Electrical power will be off from 10am to 2pm because of maintenance work by the power company.",
    "An electrical fault near the gate has been repaired. Thank you for reporting it.",
    "Loose electrical wires near the car park are dangerous; keep away until they are fixed.",
    "A computing company has donated twenty desktops to the college.",
    "A seminar on cloud computing will be held for everyone in the main hall {WHEN}.",
    "The accounting software licences expire at the end of the month. The finance office will renew them.",
    "Temperatures have risen by two degrees this week, so drink plenty of water.",
    "Please take a degree of caution on the wet floors near the dining hall.",
    "The diploma printing machine at the registrar is under repair. Certificates will be printed next week.",
    "Visitors attending the degree ceremony should enter through the south gate.",
    "The VETA board will visit the college {WHEN}. Please keep the workshops tidy.",
    "The public bus operators have announced a strike {WHEN}. Plan your journey early.",
    "The bus to town leaves at 4pm from the main gate. Bus tickets are sold at the reception.",
    "A bus driver is needed for the college trip. Contact the transport office.",
    "Bus passes for the new term are ready for collection at the transport office.",
    "The college bus broke down this morning and will be repaired by evening.",
    "The BUS stop near the gate has been moved 50 metres to the left.",
    "Business plan competition entries must be sent to the innovation office {WHEN}. All students may enter.",
    "The accounting office will be closed for stock taking {WHEN}.",
    "An electrical engineer from the power company will inspect the substation {WHEN}.",
    "The civil works on the new road will cause delays at the main gate {WHEN}.",
    "Mechanical parts for the generator have arrived and will be fitted {WHEN}.",
    "The building engineering contractors will start work on the new hostel block {WHEN}.",
    "Information technology equipment must be handed in to the stores before the break.",
    "A degree certificate verification letter can be requested at the registrar by any graduate.",
]
LEVEL_INCIDENTAL = [
    "The {L} {PLACE} will be repainted {WHEN}. Please avoid parking nearby.",
    "Last year's {L} results are displayed on the notice board. Any student may inspect them.",
    "{L} is a prerequisite for the {SUBJECT} module. Interested {L2} students may apply.",
    "New books on {L} {SUBJECT} have arrived at the library. All students may borrow them.",
    "The Principal praised the {L} students for their performance last year. The next competition is open to all.",
    "The college congratulates the {L} student who won the {PRIZE}. A reception for all students follows.",
    "Parking near the {L} lecture block is restricted this week.",
    "The {L} syllabus has been reviewed by the academic board; changes will be announced later.",
    "Results from the {L} appeals committee were published in the dean's report.",
    "The {L} classroom is booked for a wedding {WHEN}. Please avoid the area.",
    "Passing {L} is a requirement for the {SUBJECT} short course. Contact the registrar for advice.",
    "The old {L} timetable has been archived and is no longer valid.",
    "A report on last semester's {L} pass rates is in the library for any interested student.",
    "The {L} lecture hall has new projectors; everyone may use them {WHEN}.",
]
CATEGORY_INCIDENTAL = [
    "The {C} printing machine at the registrar is under repair.", "Visitors attending the {C} ceremony should enter through the south gate.",
    "The {C} programme was reviewed by the academic board last year; no action is needed.",
    "The {C} timetable of the previous semester has been archived.", "The {C} board will visit the college {WHEN}.",
    "Fees for the {C} programme were approved by the board last year.", "A seminar on {C} accreditation was held for staff {WHEN}.",
]
FUNDING_INCIDENTAL = [
    "The HESLB chairman visited the college {WHEN} and thanked staff for their cooperation.",
    "HESLB has opened the loan application window for next year. New applicants should visit the HESLB website.",
    "A talk on managing your loan wisely will be given by a bank representative. Everyone is welcome.",
    "Scholarship opportunities abroad are open to all students with good grades.",
    "Private cars may not park near the main gate during the ceremony.", "Private security guards will be posted at the gates during the open day.",
    "The government has announced a public holiday {WHEN}. Classes resume afterwards.",
    "Sponsors and parents are invited to the open day on Saturday.", "The student union is looking for sponsorship for the cultural festival.",
    "A government circular requires all institutions to display their service charters.",
    "The library is receiving funds from the government for new books; suggestions from students are welcome.",
    "The self-service printing machine is now working in the library.", "A seminar on repaying loans after graduation will be held {WHEN}.",
    "The accounts office will be closed for stock taking {WHEN}. Fee payments can be made at the bank.",
    "A fair for scholarships from several universities abroad will be held in the main hall {WHEN}.",
    "The HESLB regional forum was hosted by the college. Officials from several institutions attended.",
    "Loan officers from a local bank will visit the college {WHEN} to open accounts for any student.",
    "Private tuition by students is not allowed on the college premises.",
]
RESIDENCE_INCIDENTAL = [
    "The football pitch behind the hostels is waterlogged; matches are postponed.",
    "The canteen near the hostels will stay open an hour longer on weekdays for everyone.",
    "The clinic next to the hostel opens daily from 8am. All students may visit.",
    "Prospective students will tour the campus {WHEN}. Volunteers are needed as guides.",
    "The charity run will take place off campus along the main road. All students may join.",
    "Outside caterers are not allowed to sell food inside the college without permission.",
    "The resident lecturer of the {PLACE} will be on leave next week.",
    "A cleanliness campaign will be conducted around the campus {WHEN}. Every student is expected to take part.",
    "Campus Wi-Fi has been extended to the outer buildings. Report problems to the help desk.",
    "The tailor's shop near the hostel gate now accepts mobile money. Open to everyone.",
    "The college is hiring a resident doctor. Applications are open to qualified candidates.",
    "A new bus stop has been built outside the college compound for the town shuttle.",
    "Students travelling home for the break should plan their transport early.",
    "The hostel roofs will be inspected by engineers {WHEN}; the inspection is for the maintenance team only.",
    "Campus security guards will patrol the grounds more often at night.",
    "A fire safety demonstration will be held in the main hall for everyone {WHEN}.",
]
GENDER_INCIDENTAL = [
    "The female counsellor, {NAME}, is available from 9am to 3pm for all students who need to talk.",
    "Women in STEM outreach day is open to every student. Come and learn about careers in engineering.",
    "{NAME}, the new female warden, will give a welcome speech in the dining hall. All students are invited.",
    "The men's football and women's netball finals are on Saturday. Everyone is invited to cheer.",
    "Boys' and girls' volleyball finals will be played {WHEN}. All students are welcome to watch.",
    "The Women in Engineering club meets every Friday at 4pm. All students are welcome to join.",
    "{NAME} and {NAME2} will lead the session. All students are welcome.",
    "The male lecturer who taught the course has retired. A new lecturer will take over {WHEN}.",
    "The new matron will introduce herself to the college at the staff meeting {WHEN}.",
    "Our guest, a female engineer from the roads agency, will address the whole college {WHEN}.",
]
GENDER_MULTI = ["Both male and female students must complete the health declaration form.",
                "Male and female students are invited to the health talk {WHEN}.",
                "Girls and boys will use separate entrances during the {EVENT}.",
                "Both boys and girls should attend the {EVENT} {WHEN}.",
                "Female students will attend at 9am and male students at 11am."]
RESIDENCE_MULTI = ["Whether you stay in the hostels or outside, you must attend the fire safety demonstration.",
                   "Both hostel residents and students living outside the hostels are invited to the town hall meeting.",
                   "Hostel residents and day scholars must collect their meal cards {WHEN}.",
                   "Students in the hostels and those who live off campus will vote {WHEN}.",
                   "Residents and non-residents alike should register for the {EVENT}."]
FUNDING_MULTI = ["Students on HESLB loans and students on private sponsorship should attend separate briefings.",
                 "HESLB loan holders and government sponsored students should see the accounts office {WHEN}.",
                 "Privately sponsored students and those funded by the government must update their records {WHEN}.",
                 "Whether you receive a HESLB loan or pay your own fees, you must clear your balance {WHEN}.",
                 "HESLB, government sponsored and private students will collect statements on different days."]


def audience_sentence(rng, parts, frames=TARGET_FRAMES, kind="target", gold_override=None):
    phrase, gold = audience(rng, parts)
    template = rng.choice(frames)
    text = template.replace("{AUD}", cap(phrase)).replace("{aud}", phrase)
    return Sent(fill(rng, text), gold_override if gold_override is not None else gold, kind)


def single_parts(rng, field):
    return random_parts(rng, [field], 1)


def multi_sentence(rng, field):
    """Sentence naming two or three different values of one field (no single audience)."""
    if field == "residence":
        return Sent(fill(rng, rng.choice(RESIDENCE_MULTI)), {"residence": {"HOSTEL", "NON_HOSTEL"}}, "multi")
    if field == "loanStatus":
        return Sent(fill(rng, rng.choice(FUNDING_MULTI)), {"loanStatus": {"HESLB", "PRIVATE", "GOVERNMENT_SPONSORED"}}, "multi")
    if field == "gender":
        return Sent(fill(rng, rng.choice(GENDER_MULTI)), {"gender": {"MALE", "FEMALE"}}, "multi")
    count = rng.choice([2, 2, 2, 3])
    if field == "department":
        names = [rng.choice(DEPT_NAMES[v]) for v in rng.sample(list(DEPT_NAMES), count)]
    else:
        if rng.random() < 0.35:
            values = list(rng.choice([("level:L4", "level:L5"), ("level:L5", "level:L6"), ("level:L7-1", "level:L7-2"),
                                      ("level:L6", "level:L7-1"), ("level:L7-2", "level:L8")]))
        else:
            values = rng.sample(["level:" + l for l in LEVEL_NAMES] + ["category:" + c for c in CATEGORY_NAMES], count)
        names = [study_surface(rng, v) for v in values]
    head = rng.choice(["students"] * 4 + ["trainees"])
    if rng.random() < 0.55:
        phrases = [", ".join(names[:-1]) + " and " + names[-1] + " " + head] * 3
    else:
        phrases = [f"{n} {head}" for n in names] + [""]
    template = rng.choice(MULTI_FRAMES)
    for slot, phrase in zip(("1", "2", "3"), phrases):
        template = template.replace("{A" + slot + "}", cap(phrase)).replace("{a" + slot + "}", phrase)
    if "{a3}" in template or "{A3}" in template:
        return multi_sentence(rng, field)
    text = fill(rng, template)
    # Every department / study mention in a multi-audience sentence names part of the audience.
    gold = {field: {m.value for m in find_mentions(text) if m.field == field}}
    return Sent(text, gold, "multi")


def incidental_sentence(rng, field=None):
    field = field or rng.choices(["department", "studyTarget", "loanStatus", "residence", "gender", "ambiguous"],
                                 [4, 3, 2.2, 2, 1.2, 3])[0]
    if field == "department":
        text = rng.choice(DEPT_INCIDENTAL).replace("{D}", rng.choice(rng.choice(list(DEPT_NAMES.values()))))
    elif field == "ambiguous":
        text = rng.choice(AMBIGUOUS_INCIDENTAL)
    elif field == "studyTarget":
        if rng.random() < 0.3:
            text = rng.choice(CATEGORY_INCIDENTAL).replace("{C}", rng.choice(rng.choice(list(CATEGORY_NAMES.values()))))
        else:
            first, second = rng.sample(list(LEVEL_NAMES), 2)
            text = rng.choice(LEVEL_INCIDENTAL).replace("{L2}", rng.choice(LEVEL_NAMES[second])).replace(
                "{L}", rng.choice(LEVEL_NAMES[first]))
            if "Interested" in text:
                # The prerequisite is incidental, the second level is the real audience.
                return Sent(fill(rng, text), {"studyTarget": {"level:" + second}}, "incidental-target")
    elif field == "loanStatus":
        text = rng.choice(FUNDING_INCIDENTAL)
    elif field == "residence":
        text = rng.choice(RESIDENCE_INCIDENTAL)
    else:
        text = rng.choice(GENDER_INCIDENTAL)
    text = text.replace("{NAME2}", rng.choice(NAMES))
    return Sent(fill(rng, text), None, "incidental")


def neutral_sentence(rng):
    return Sent(rng.choice(NEUTRAL), None, "neutral")


def all_sentence(rng):
    text = rng.choice(ALL_STATEMENTS).replace("{ACTION_PLAIN}", rng.choice(
        ["bring their identity cards", "check the notice board", "keep the campus clean", "attend the assembly"]))
    return Sent(text, None, "all")


def closing_sentence(rng):
    return Sent(rng.choice(CLOSINGS) or "Thank you.", None, "closing")


def exclusion_sentence(rng):
    field = rng.choices(EMPTY, [4, 4, 2, 2, 1])[0]
    parts = single_parts(rng, field)
    sent = audience_sentence(rng, parts, EXCLUSION_FRAMES, "exclusion", gold_override={})
    return sent


def volunteer_sentence(rng):
    parts = single_parts(rng, rng.choice(["department", "studyTarget"]))
    return audience_sentence(rng, parts, VOLUNTEER_FRAMES, "volunteer", gold_override={})


def signature_sentence(rng):
    text = rng.choice(["Issued by the {D} department.", "Regards, Head of {D} Department.", "From the {D} office.",
                       "Signed: Head of Department, {D}.", "Posted by the {D} department secretary.",
                       "Approved by the {D} department board."])
    return Sent(text.replace("{D}", rng.choice(rng.choice(list(DEPT_NAMES.values())))), None, "signature")


def target_title(rng, parts):
    phrase, gold = audience(rng, parts)
    template = rng.choice(TITLE_FRAMES_AUD)
    text = template.replace("{AUD}", cap(phrase)).replace("{aud}", phrase).replace("{TOPIC}", rng.choice(TOPICS))
    return Sent(text, gold, "title-target")


def topic_title(rng):
    return Sent(rng.choice(NEUTRAL_TITLES + [cap(rng.choice(TOPICS))] * 3), None, "title")


# --------------------------------------------------------------------------- notices

def make_notice(rng):
    """Return (title Sent, [body Sent...], format string). The first body sentences may carry the audience."""
    kind = rng.choices(["targeted", "targeted-title-only", "general", "incidental", "exclusion", "multi", "volunteer", "all"],
                       [30, 6, 12, 22, 7, 8, 3, 6])[0]
    body = []
    title = topic_title(rng)
    if kind in ("targeted", "targeted-title-only"):
        parts = random_parts(rng)
        if kind == "targeted-title-only":
            title = target_title(rng, parts)
        else:
            body.append(audience_sentence(rng, parts))
            if rng.random() < 0.3:
                title = target_title(rng, parts)
            if rng.random() < 0.18:
                body.append(audience_sentence(rng, parts, kind="target2"))
    elif kind == "incidental":
        body.append(incidental_sentence(rng))
        if rng.random() < 0.4:
            body.append(incidental_sentence(rng))
    elif kind == "exclusion":
        body.append(exclusion_sentence(rng))
    elif kind == "multi":
        body.append(multi_sentence(rng, rng.choices(EMPTY, [4, 4, 2, 2, 1])[0]))
    elif kind == "volunteer":
        body.append(all_sentence(rng))
        body.append(volunteer_sentence(rng))
    elif kind == "all":
        body.append(all_sentence(rng))
        if rng.random() < 0.5:
            body.append(incidental_sentence(rng))
    else:
        body.append(neutral_sentence(rng))
    # Filler: neutral and incidental sentences, signatures and closings make the notice look real.
    for _ in range(rng.choices([0, 1, 2, 3, 5, 7], [30, 28, 18, 12, 8, 4])[0]):
        roll = rng.random()
        if kind in ("general", "incidental", "all", "volunteer") or roll < 0.55:
            sentence = neutral_sentence(rng)
        elif roll < 0.8:
            sentence = incidental_sentence(rng)
        elif roll < 0.9:
            sentence = signature_sentence(rng)
        else:
            sentence = closing_sentence(rng)
        body.insert(rng.randrange(len(body) + 1), sentence)
    if rng.random() < 0.2:
        body.append(signature_sentence(rng))
    if rng.random() < 0.15:
        body.append(closing_sentence(rng))
    if kind != "all" and kind in ("targeted", "targeted-title-only", "general", "incidental") and rng.random() < 0.02:
        body.append(all_sentence(rng))
    return title, body


def render(rng, title, body):
    """Apply formatting noise that real notices have. Returns (list of (text, is_title, gold))."""
    style = rng.random()
    sentences = [(title, True)] + [(s, False) for s in body]
    out = []
    for sentence, is_title in sentences:
        text = sentence.text
        if style < 0.07:
            text = text.upper()
        elif style < 0.10:
            text = text.lower()
        elif style < 0.16 and not is_title:
            text = text.rstrip(".")
        if not is_title and rng.random() < 0.06:
            text = rng.choice(["- ", "* ", "1. ", "2) ", "\u2022 "]) + text
        if is_title and rng.random() < 0.08 and not text.endswith(":"):
            text = rng.choice(["NOTICE: ", "ATTENTION: ", "Reminder: "]) + text
        out.append((text, is_title, sentence.gold))
    if rng.random() < 0.08 and len(out) > 2:
        greeting = rng.choice(GREETINGS)
        out.insert(1, (greeting, False, {field: set() for field in EMPTY}))
    return out


def generate(rng, count):
    for _ in range(count):
        title, body = make_notice(rng)
        yield render(rng, title, body)
