#!/usr/bin/env python3
"""Read-only checks for a running local CampusFeed demonstration."""
import argparse
import json
import sys
import urllib.error
import urllib.request


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--api", default="http://127.0.0.1:8080/api",
                        help="API base URL; use http://localhost:4200/api to check the frontend proxy")
    parser.add_argument("--ml", default="http://127.0.0.1:8090")
    parser.add_argument("--local-demo", action="store_true",
                        help="Check seeded local accounts using the shared demo password")
    args = parser.parse_args()

    def request(url, payload=None, token=None):
        headers = {"Accept": "application/json"}
        if payload is not None:
            headers["Content-Type"] = "application/json"
        if token:
            headers["Authorization"] = "Bearer " + token
        req = urllib.request.Request(url, data=json.dumps(payload).encode() if payload is not None else None,
                                     headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=15) as response:
                if response.headers.get_content_type() != "application/json":
                    raise ValueError("Expected JSON from " + url +
                                     ". If this is the frontend, restart it with npm start to enable the API proxy.")
                return json.load(response)
        except urllib.error.HTTPError as error:
            raise ValueError(f"{url} returned HTTP {error.code} {error.reason}") from error
        except urllib.error.URLError as error:
            raise ValueError(f"Cannot reach {url}: {error.reason}") from error

    try:
        api = args.api.rstrip("/")
        assert request(api + "/meta/departments"), "No departments returned"
        assert request(api + "/meta/levels"), "No study levels returned"
        print("Campus catalogue available")
        ml = args.ml.rstrip("/")
        health = request(ml + "/health")
        assert health["status"] == "ready", "Neural service not ready"
        routed = request(ml + "/route", {"title": "Campus library hours",
                                          "body": "The library opens at 8 am for all students."})
        assert isinstance(routed["ready"], bool), "Invalid routing response"
        print("Neural service responding, model version", health.get("modelVersion"))
        if args.local_demo:
            for email in ("ict.l4.hostel@campusfeed.test", "ict.l4.outside@campusfeed.test",
                          "super.admin@campusfeed.test"):
                token = request(api + "/auth/login", {"email": email, "password": "password"})["accessToken"]
                account = request(api + "/auth/me", token=token)
                assert account["email"] == email, "Unexpected account"
                if account["role"] == "STUDENT":
                    assert isinstance(request(api + "/students/me/feed?page=0", token=token)["items"], list)
                else:
                    assert request(api + "/staff/ai-evaluation", token=token)["results"]
                print("Account access passed:", email)
    except (AssertionError, KeyError, ValueError, OSError, urllib.error.URLError) as error:
        print("Check failed:", error, file=sys.stderr)
        return 1
    print("Read-only checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
