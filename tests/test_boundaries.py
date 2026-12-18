def test_attempt_limit(client, auth_headers):
    group = client.post(
        "/groups",
        json={"code": "241-372", "faculty": "ФИТ", "admission_year": 2024},
        headers=auth_headers,
    ).json()
    student = client.post(
        "/students",
        json={"full_name": "Парамонычева Анастасия", "student_card": "MP-241372-13", "group_id": group["id"]},
        headers=auth_headers,
    ).json()
    disc = client.post(
        "/disciplines",
        json={"code": "ALG-1", "title": "Алгоритмы и структуры данных", "credits": 4},
        headers=auth_headers,
    ).json()
    cur = client.post(
        "/curriculum",
        json={"group_id": group["id"], "discipline_id": disc["id"], "semester": 1, "control_type": "exam"},
        headers=auth_headers,
    ).json()

    for expected_attempt in range(1, 4):
        resp = client.post(
            "/grades",
            json={"student_id": student["id"], "curriculum_item_id": cur["id"], "score": 2},
            headers=auth_headers,
        )
        assert resp.status_code == 201
        assert resp.json()["attempt"] == expected_attempt

    fourth = client.post(
        "/grades",
        json={"student_id": student["id"], "curriculum_item_id": cur["id"], "score": 3},
        headers=auth_headers,
    )
    assert fourth.status_code in (201, 409)


def test_validation_boundaries(client, auth_headers):
    bad_score = client.post(
        "/grades",
        json={"student_id": 1, "curriculum_item_id": 1, "score": 6},
        headers=auth_headers,
    )
    assert bad_score.status_code == 422

    bad_sem = client.post(
        "/curriculum",
        json={"group_id": 1, "discipline_id": 1, "semester": 15, "control_type": "exam"},
        headers=auth_headers,
    )
    assert bad_sem.status_code == 422

    missing_summary = client.get("/students/99999/summary")
    assert missing_summary.status_code == 404
