#!/usr/bin/env python3
"""Publish labelled notices through the local API for the CampusFeed demo."""
import argparse
import json
import urllib.error
import urllib.request


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=8080)
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error('port must be between 1 and 65535')
    base = f'http://127.0.0.1:{args.port}/api'

    def request(path, token=None, payload=None):
        headers = {'Accept': 'application/json'}
        if token:
            headers['Authorization'] = f'Bearer {token}'
        if payload is not None:
            headers['Content-Type'] = 'application/json'
        req = urllib.request.Request(base + path, headers=headers,
                                     data=json.dumps(payload).encode() if payload is not None else None)
        with urllib.request.urlopen(req, timeout=15) as response:
            return json.load(response)

    def publish(email, notice):
        token = request('/auth/login', payload={'email': email, 'password': 'password'})['accessToken']
        existing = next((item for item in request('/staff/notices', token) if item['title'] == notice['title']), None)
        if existing:
            print(f"{existing['title']} already exists ({existing['status']}); left unchanged")
            return
        draft = request('/staff/notices', token, notice)
        published = request(f"/staff/notices/{draft['id']}/publish", token, {})
        print(f"Published {published['id']}: {published['title']}")

    departments = request('/meta/departments')
    ict = next((department['id'] for department in departments if department['code'] == 'ICT'), None)
    if ict is None:
        raise SystemExit('ICT department is missing. Apply Flyway migrations first.')
    publish('demo.ict.staff@campusfeed.test', {
        'title': '[Demo] ICT Level 4 hostel briefing',
        'body': 'Demonstration notice for ICT Level 4 students staying in the college hostel.',
        'type': 'NEWS', 'departmentId': ict, 'levelCode': 'L4', 'residence': 'HOSTEL',
    })
    publish('demo.super.admin@campusfeed.test', {
        'title': '[Demo] College noticeboard introduction',
        'body': 'This demonstration notice is available to all student profiles.',
        'type': 'NEWS',
    })


if __name__ == '__main__':
    try:
        main()
    except (urllib.error.URLError, TimeoutError, ValueError) as error:
        raise SystemExit(f'Demo notice setup failed: {error}') from error
