import sys
import uuid

import httpx


def main():
    base, expected = sys.argv[1:]
    if not base.startswith(("http://", "https://")):
        raise SystemExit("HTTP URL required")

    def request(path, payload=None, headers=None):
        response = httpx.request(
            "POST" if payload is not None else "GET",
            base + path,
            json=payload,
            headers=headers,
            timeout=10,
        )
        response.raise_for_status()
        return response.json()

    if request("/health")["status"] != "ok":
        raise SystemExit("Unhealthy release")
    if request("/version")["version"] != expected:
        raise SystemExit("Wrong version")
    home = httpx.get(base + "/", timeout=10)
    if home.status_code != 200 or "Учёт успеваемости студентов" not in home.text:
        raise SystemExit("Web UI check failed")

    suffix = uuid.uuid4().hex[:10]
    unauth = httpx.post(
        base + "/groups",
        json={"code": "unauth-" + suffix, "faculty": "FIT", "admission_year": 2024},
        timeout=10,
    )
    if unauth.status_code != 401:
        raise SystemExit("Unauthenticated write was not rejected")

    username = "rel_" + suffix
    password = "RelPass_" + suffix + "!"
    request("/auth/register", {"username": username, "password": password, "role": "teacher"})
    token = request("/auth/login", {"username": username, "password": password})["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    group = request(
        "/groups",
        {"code": "G-" + suffix, "faculty": "FIT", "admission_year": 2024},
        headers=headers,
    )
    if not any(item["id"] == group["id"] for item in request("/groups")):
        raise SystemExit("Database group check failed")
    student = request(
        "/students",
        {"full_name": "Release Student " + suffix, "student_card": "SC-" + suffix, "group_id": group["id"]},
        headers=headers,
    )
    discipline = request(
        "/disciplines",
        {"code": "D-" + suffix, "title": "Release Discipline " + suffix, "credits": 4},
        headers=headers,
    )
    curriculum = request(
        "/curriculum",
        {
            "group_id": group["id"],
            "discipline_id": discipline["id"],
            "semester": 5,
            "control_type": "exam",
        },
        headers=headers,
    )
    first = request(
        "/grades",
        {
            "student_id": student["id"],
            "curriculum_item_id": curriculum["id"],
            "score": 2,
            "comment": "first attempt",
        },
        headers=headers,
    )
    if first["attempt"] != 1:
        raise SystemExit("Unexpected first attempt number")
    second = request(
        "/grades",
        {
            "student_id": student["id"],
            "curriculum_item_id": curriculum["id"],
            "score": 5,
            "comment": "retake passed",
        },
        headers=headers,
    )
    if second["attempt"] != 2:
        raise SystemExit("Unexpected retake attempt number")
    duplicate_pass = httpx.post(
        base + "/grades",
        json={"student_id": student["id"], "curriculum_item_id": curriculum["id"], "score": 4},
        headers=headers,
        timeout=10,
    )
    if duplicate_pass.status_code != 409:
        raise SystemExit("Already-passed grade rule failed")
    summary = request(f"/students/{student['id']}/summary")
    if summary["passed_items"] != 1 or summary["academic_debts"] != 0 or summary["gpa"] != 5.0:
        raise SystemExit("Student summary rule failed")
    print("PASS: release health, version, web UI, auth, grading rules, retake and summary")


if __name__ == "__main__":
    main()
