#!/usr/bin/env python3
"""Publish labelled local demo notices with photos and reviewed audience suggestions."""
import argparse
import json
from pathlib import Path
import urllib.error
import urllib.request
import uuid

ROOT = Path(__file__).resolve().parents[1]
PHOTOS = {
    "food": "1005428685573955150.jpeg",
    "class": "1098456165372549265.jpeg",
    "meeting": "1139199668279947757.jpeg",
    "lab": "847802698572756756.jpeg",
    "football": "869054059365696441.jpeg",
    "basketball": "884957395543381424.jpeg",
    "hostel": "991706780509679189.jpeg",
    "campus": "campus-preview.jpeg",
    "workshop": "Practical work at WCC_ Image supplied by WCC.jpeg",
}

# All events and offers below are fictional examples for local demonstrations.
# Audience columns are reviewed targets. An empty field means unrestricted.
NOTICES = [
    ("Examination timetable briefing", "All students can attend a briefing on how to read the examination timetable.", "NEWS", "", "", "", "meeting"),
    ("ICT laboratory maintenance", "ICT students should check the lab booking board before using the computers during maintenance.", "NEWS", "ICT", "", "", "lab"),
    ("Level Four ICT hostel meeting", "Level 4 ICT hostel residents are invited to discuss study room access with the residence team.", "NEWS", "ICT", "level:L4", "HOSTEL", "hostel"),
    ("Electrical practical orientation", "Electrical Engineering VETA students will review workshop safety and practical session arrangements.", "NEWS", "EE", "category:VETA", "", "workshop"),
    ("Diploma library orientation", "Diploma students can join a library orientation covering catalogue searches and borrowing.", "NEWS", "", "category:DIPLOMA", "", "class"),
    ("Degree project proposal briefing", "Degree students are invited to review the structure of a project proposal.", "NEWS", "", "category:DEGREE", "", "meeting"),
    ("Business revision discussion", "Business and Accounting Level 5 students can review revision topics in a guided discussion.", "NEWS", "BUS", "level:L5", "", "class"),
    ("Mechanical workshop update", "Mechanical Engineering students should review the updated practical workshop arrangements.", "NEWS", "MECH", "", "", "workshop"),
    ("Civil drawing review", "Civil Engineering Level 6 students are invited to a drawing review session.", "NEWS", "CIVIL", "level:L6", "", "class"),
    ("Hostel study room hours", "College hostel residents can review the proposed study room opening hours with the residence team.", "NEWS", "", "", "HOSTEL", "hostel"),
    ("ICT Level Five lab briefing", "ICT Level Five students should attend the briefing on lab workstation procedures.", "NEWS", "ICT", "level:L5", "", "lab"),
    ("College sports fixtures", "All students can view the proposed football and basketball fixtures at the sports office.", "NEWS", "", "", "", "football"),
    ("Campus lunch menu", "The canteen menu includes ugali, vegetables, beans and grilled chicken for students.", "ADVERT", "", "", "", "food"),
    ("Basketball practice sign-up", "All students interested in basketball can register their interest with the sports office.", "ADVERT", "", "", "", "basketball"),
    ("ICT coding study group", "ICT diploma students are invited to a peer coding study group in the computer lab.", "ADVERT", "ICT", "category:DIPLOMA", "", "lab"),
    ("Hostel reading group", "Students staying in college hostels can join an evening reading group in the shared study room.", "ADVERT", "", "", "HOSTEL", "hostel"),
    ("Business accounting study circle", "Business and Accounting diploma students can join a peer session on financial statements.", "ADVERT", "BUS", "category:DIPLOMA", "", "class"),
    ("Mechanical practical peer session", "Mechanical Engineering VETA students can join a supervised practical skills discussion.", "ADVERT", "MECH", "category:VETA", "", "workshop"),
    ("Electrical revision group", "Electrical Engineering Level 4 students can register interest in a circuit theory revision group.", "ADVERT", "EE", "level:L4", "", "workshop"),
    ("Civil design discussion", "Civil Engineering degree students can join a design discussion hosted by the academic team.", "ADVERT", "CIVIL", "category:DEGREE", "", "meeting"),
    ("Football club registration", "All students interested in football can ask the sports office about club registration.", "ADVERT", "", "", "", "football"),
    ("ICT Level Four peer tutoring", "ICT Level Four students living outside the hostel can join a daytime peer tutoring session.", "ADVERT", "ICT", "level:L4", "NON_HOSTEL", "lab"),
    ("Canteen meal feedback", "All students can share feedback about the sample lunch menu with the canteen team.", "ADVERT", "", "", "", "food"),
    ("Degree presentation practice", "Degree students can join a practice session on presenting project work to classmates.", "ADVERT", "", "category:DEGREE", "", "meeting"),
]


FUNDING_NOTICES = [
    ("HESLB records briefing", "HESLB loan recipients are invited to review their records with the accounts office.",
     "NEWS", "", "", "", "class", "HESLB"),
    ("Private funding support meeting", "Privately funded students can attend a meeting about campus fee support resources.",
     "NEWS", "", "", "", "meeting", "PRIVATE"),
    ("Government sponsorship records session", "Government sponsored students can review their funding records at the accounts office.",
     "NEWS", "", "", "", "class", "GOVERNMENT_SPONSORED"),
    ("HESLB student study group", "HESLB loan recipients can register interest in a peer study group.",
     "ADVERT", "", "", "", "class", "HESLB"),
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8080)
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error("Invalid port")
    base = f"http://127.0.0.1:{args.port}/api"

    def call(path, token=None, data=None, method=None, content_type="application/json"):
        headers = {"Accept": "application/json"}
        if token:
            headers["Authorization"] = "Bearer " + token
        if data is not None:
            headers["Content-Type"] = content_type
            if not isinstance(data, bytes):
                data = json.dumps(data).encode()
        req = urllib.request.Request(base + path, data=data, headers=headers, method=method)
        with urllib.request.urlopen(req, timeout=20) as response:
            body = response.read()
            return json.loads(body) if body else None

    def upload(post_id, token, key):
        path = ROOT / "frontend/public" / PHOTOS[key]
        boundary = "CampusFeed" + uuid.uuid4().hex
        prefix = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"notice.jpg\""
                  "\r\nContent-Type: image/jpeg\r\n\r\n").encode()
        body = prefix + path.read_bytes() + f"\r\n--{boundary}--\r\n".encode()
        call(f"/staff/notices/{post_id}/photo", token, body, "PUT", f"multipart/form-data; boundary={boundary}")

    departments = {d["code"]: d["id"] for d in call("/meta/departments")}
    sessions = {}
    for email in ("ict.staff@campusfeed.test", "super.admin@campusfeed.test"):
        token = call("/auth/login", data={"email": email, "password": "password"})["accessToken"]
        sessions[email] = (token, {n["title"]: n for n in call("/staff/notices", token)})

    count = 0
    rows = [row + ("",) for row in NOTICES] + FUNDING_NOTICES
    for title, body, kind, department, study, residence, photo, loan in rows:
        email = "ict.staff@campusfeed.test" if department == "ICT" else "super.admin@campusfeed.test"
        token, existing = sessions[email]
        prior = existing.get(title)
        if prior and prior["status"] != "DRAFT":
            print("Skipped existing:", title)
            continue

        # Ask the model, then accept only fields that match the reviewed demo audience.
        suggestion = call("/staff/audience-suggestions", token, {"title": title, "body": body})
        suggested_department = suggestion.get("department") or {}
        suggested_study = suggestion.get("studyTarget") or {}
        suggested_residence = suggestion.get("residence") or {}
        suggested_loan = suggestion.get("loanStatus") or {}
        matched = []
        if department and suggested_department.get("code") == department:
            matched.append("department")
        if study and suggested_study.get("value") == study:
            matched.append("study")
        if residence and suggested_residence.get("value") == residence:
            matched.append("residence")
        if loan and suggested_loan.get("value") == loan:
            matched.append("funding")
        # Use matching model fields after review; retain the reviewed target for
        # missing or conflicting suggestions so demo delivery stays predictable.
        reviewed_study = suggested_study["value"] if "study" in matched else study
        reviewed_residence = suggested_residence["value"] if "residence" in matched else residence
        department_id = suggested_department["id"] if "department" in matched else (
            departments[department] if department else None)
        payload = {"title": title, "body": body, "type": kind,
                   "departmentId": department_id,
                   "levelCode": reviewed_study[6:] if reviewed_study.startswith("level:") else None,
                   "category": reviewed_study[9:] if reviewed_study.startswith("category:") else None,
                   "residence": reviewed_residence or None,
                   "loanStatus": suggested_loan["value"] if "funding" in matched else loan or None}
        draft = call(f"/staff/notices/{prior['id']}", token, payload, "PUT") if prior else call("/staff/notices", token, payload)
        upload(draft["id"], token, photo)
        call(f"/staff/notices/{draft['id']}/publish", token, {})
        count += 1
        print(f"Published {draft['id']}: {title} | AI matches: {', '.join(matched) or 'no matching suggestions'}")
    print(f"Published {count} demo notices.")


if __name__ == "__main__":
    try:
        main()
    except (urllib.error.URLError, OSError, ValueError, KeyError) as error:
        raise SystemExit(f"Demo seeding stopped: {error}") from error
