"""Extra training notices shared by both trainers.

The original synthetic data always put the audience phrase in one of three fixed templates, so
the networks learned to treat ordinary words ("in", "students", "campus") as audience evidence
and invented residence or funding targets for notices that name none. These generators add
(1) neutral notices with no target, (2) incidental mentions that are not targeting,
(3) notices naming two departments or levels, which one field cannot express, and
(4) real targets written inside varied sentences.
"""

NEUTRAL = [
    ("Volleyball league", "The inter-class volleyball league starts next week on the sand court."),
    ("Cultural day", "Cultural day celebrations will include traditional dances, poetry and food stalls."),
    ("Library renovation", "The reading hall will be repainted and some shelves will move to the annex."),
    ("ID card replacement", "Lost identity cards can be replaced at the security office for a small fee."),
    ("Graduation gowns", "Gowns for the graduation ceremony can be hired from the stores until the end of the month."),
    ("Security notice", "Please keep your belongings with you and report suspicious people to the guards."),
    ("Blood donation", "Volunteers are needed for the blood donation drive organised with the regional hospital."),
    ("Bus schedule", "The shuttle to town leaves the main gate every hour from eight in the morning."),
    ("Printing services", "The printing shop has new opening hours and now accepts mobile money payments."),
    ("Invigilation", "Lecturers should collect invigilation schedules from the examinations office."),
    ("Car park", "Private cars may not park near the main gate during the ceremony."),
    ("Fire drill", "A fire drill will take place on Tuesday. Leave the building calmly when the alarm sounds."),
    ("Cleaning day", "A campus cleaning day is planned for Saturday. Gloves and bags will be provided."),
    ("Power outage", "Electricity will be cut for two hours while the transformer is serviced."),
    ("Bookshop sale", "The bookshop is selling reference books at half price this week."),
    ("Entrepreneurship talk", "A guest speaker will talk about starting a small business after college."),
    ("Alumni meeting", "Former students will meet in the conference room to discuss mentoring."),
    ("Charity walk", "Join the charity walk around the campus road to support the children's ward."),
    ("Chapel service", "The weekly service takes place in the chapel on Sunday morning."),
    ("Lost and found", "Found items are kept at the reception desk and can be claimed with a description."),
    ("Fee statements", "Fee statements can be collected from the accounts office during working hours."),
    ("Public holiday", "The government has announced a public holiday so the college will be closed on Monday."),
    ("Farewell dinner", "A farewell dinner for retiring staff will be held in the dining hall on Friday evening."),
    ("Student council", "Nominations for the student council close on Wednesday at four in the afternoon."),
    ("Debate club", "The debate club meets every Thursday in the lecture theatre to practise public speaking."),
    ("Photography club", "New members are welcome to join the photography club and borrow cameras."),
    ("Noise reminder", "Please keep noise low near the lecture rooms while examinations are in progress."),
    ("Water saving", "Report leaking taps to the maintenance office so water can be saved."),
    ("Open day", "Visitors and parents are invited to the open day to see the workshops and classrooms."),
    ("Lecture room change", "The morning lecture has moved to the large theatre because of repairs."),
    ("Wi-Fi password", "The campus network password has changed. Visit the help desk to receive it."),
    ("Textbook donation", "Donate old textbooks at the library desk so that others can borrow them."),
    ("Tree planting", "Plant a tree with the environment club on the hill behind the lecture rooms."),
    ("Staff meeting", "Heads of sections should attend the planning meeting in the boardroom at ten."),
    ("Music night", "Musicians are invited to perform at the music night in the open air theatre."),
    ("Parking permits", "Staff parking permits must be renewed at the administration block."),
]

FOLLOW_UPS = [
    "Please arrive on time.", "Everyone is welcome.", "Contact the office for more details.",
    "Bring your identity card.", "More information is on the notice board.", "Thank you for your cooperation.",
    "Questions can be sent to the secretary.", "The programme begins promptly.", "", "", "",
]

ALL_SCOPES = ["all students", "everyone at the college", "all college students", "every student", ""]

FRAMES = [
    "{scope} must attend the {event} on Monday.",
    "Please note that {scope} should collect their forms from the registrar.",
    "All {scope} are reminded to check the board before Friday.",
    "Notice to {scope}: the {event} has been rescheduled.",
    "The college invites {scope} to the {event}.",
    "{scope} who are interested may register at the office.",
    "Attention {scope}! The {event} takes place this week.",
]
EVENTS = ["orientation", "briefing", "meeting", "practical session", "training day", "survey", "seminar", "clinic day"]

INCIDENTAL_PLACES = ["lab", "workshop", "office", "computer room", "drawing room", "classroom block"]
INCIDENTAL_FACILITIES = ["clinic", "bookshop", "bus stop", "printing shop", "tailor", "canteen annex"]
MODULES = ["advanced networking", "thermodynamics", "project management", "circuit analysis", "surveying"]


def neutral_text(rng):
    title, sentence = rng.choice(NEUTRAL)
    scope = rng.choice(ALL_SCOPES)
    tail = (rng.choice(FOLLOW_UPS) + (f" Open to {scope}." if scope and rng.random() < 0.5 else "")).strip()
    return f"{title}. {sentence} {tail}".strip()


def framed(rng, scope):
    """Put an audience phrase inside one of several sentence frames."""
    return rng.choice(FRAMES).format(scope=scope, event=rng.choice(EVENTS))


def incidental_examples(rng, count, departments, studies, residences):
    """Return (text, labels) pairs where department, level or hostel words are not targeting."""
    none = {"department": "NONE", "studyTarget": "NONE", "residence": "NONE"}
    real_levels = [k for k in studies if k.startswith("level:")]
    out = []
    for _ in range(count):
        kind = rng.randrange(6)
        dept = rng.choice([k for k in departments if k != "NONE"])
        dept_phrase = rng.choice(departments[dept])
        level = rng.choice(real_levels)
        level_phrase = rng.choice(studies[level])
        labels = dict(none)
        if kind == 0:  # a department place, not a department audience
            text = f"The {dept_phrase} {rng.choice(INCIDENTAL_PLACES)} will be closed for cleaning. All students should use the library."
        elif kind == 1:  # prerequisite level plus a real target level
            target = rng.choice([k for k in real_levels if k != level])
            target_phrase = rng.choice(studies[target])
            text = f"{level_phrase} is a prerequisite for the {rng.choice(MODULES)} module. Interested {target_phrase} students may apply."
            labels["studyTarget"] = target
        elif kind == 2:  # level mentioned only as history
            text = f"Last year's {level_phrase} results are available at the registrar. Any student may request a copy."
        elif kind == 3:  # hostel as a location
            place = rng.choice(residences["HOSTEL"])
            text = f"The {rng.choice(INCIDENTAL_FACILITIES)} is next to the hostel and is open daily. All students may visit." if place else ""
        elif kind == 4:  # two departments: one field cannot express this
            other = rng.choice([k for k in departments if k not in ("NONE", dept)])
            text = f"{dept_phrase} and {rng.choice(departments[other])} can book the computer room this week."
        else:  # two levels
            other = rng.choice([k for k in real_levels if k != level])
            text = f"{level_phrase} and {rng.choice(studies[other])} students should collect their timetables."
        out.append((text, labels))
    return out
