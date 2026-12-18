def _seed_context(client, auth_headers):
    g1 = client.post(
        "/groups",
        json={"code": "241-372", "faculty": "ФИТ", "admission_year": 2024},
        headers=auth_headers,
    ).json()
    g2 = client.post(
        "/groups",
        json={"code": "241-371", "faculty": "ФИТ", "admission_year": 2024},
        headers=auth_headers,
    ).json()
    s1 = client.post(
        "/students",
        json={"full_name": "Палехова Мария Алексеевна", "student_card": "MP-241372-12", "group_id": g1["id"]},
        headers=auth_headers,
    ).json()
    d1 = client.post(
        "/disciplines",
        json={"code": "DEVOPS-5", "title": "Методология и практики DevOps", "credits": 4},
        headers=auth_headers,
    ).json()
    d2 = client.post(
        "/disciplines",
        json={"code": "SIEM-5", "title": "Мониторинг событий ИБ", "credits": 3},
        headers=auth_headers,
    ).json()
    c1 = client.post(
        "/curriculum",
        json={"group_id": g1["id"], "discipline_id": d1["id"], "semester": 5, "control_type": "exam"},
        headers=auth_headers,
    ).json()
    c2 = client.post(
        "/curriculum",
        json={"group_id": g1["id"], "discipline_id": d2["id"], "semester": 5, "control_type": "exam"},
        headers=auth_headers,
    ).json()
    c_other = client.post(
        "/curriculum",
        json={"group_id": g2["id"], "discipline_id": d1["id"], "semester": 5, "control_type": "exam"},
        headers=auth_headers,
    ).json()
    return s1, c1, c2, c_other


def test_grade_rules_comment_and_summary(client, auth_headers):
    s1, c1, c2, c_other = _seed_context(client, auth_headers)

    # Wrong group curriculum rejected
    wrong_group = client.post(
        "/grades",
        json={"student_id": s1["id"], "curriculum_item_id": c_other["id"], "score": 5},
        headers=auth_headers,
    )
    assert wrong_group.status_code == 409

    # First attempt fails (score 2) -> creates debt
    fail_grade = client.post(
        "/grades",
        json={
            "student_id": s1["id"],
            "curriculum_item_id": c1["id"],
            "score": 2,
            "comment": "Не выполнена практическая часть",
        },
        headers=auth_headers,
    )
    assert fail_grade.status_code == 201
    assert fail_grade.json()["attempt"] == 1
    assert fail_grade.json()["comment"] == "Не выполнена практическая часть"

    summary_debt = client.get(f"/students/{s1['id']}/summary").json()
    assert summary_debt["academic_debts"] == 1
    assert summary_debt["passed_items"] == 0
    assert summary_debt["gpa"] == 2.0

    # Retake passes with score 5 -> closes debt
    pass_grade = client.post(
        "/grades",
        json={
            "student_id": s1["id"],
            "curriculum_item_id": c1["id"],
            "score": 5,
            "comment": "Успешная пересдача",
        },
        headers=auth_headers,
    )
    assert pass_grade.status_code == 201
    assert pass_grade.json()["attempt"] == 2

    # Second pass on already passed discipline is forbidden
    dup_pass = client.post(
        "/grades",
        json={"student_id": s1["id"], "curriculum_item_id": c1["id"], "score": 4},
        headers=auth_headers,
    )
    assert dup_pass.status_code == 409

    # Add second discipline grade 4
    g_second = client.post(
        "/grades",
        json={"student_id": s1["id"], "curriculum_item_id": c2["id"], "score": 4},
        headers=auth_headers,
    )
    assert g_second.status_code == 201

    summary_ok = client.get(f"/students/{s1['id']}/summary").json()
    assert summary_ok["academic_debts"] == 0
    assert summary_ok["passed_items"] == 2
    assert summary_ok["gpa"] == 4.5

    debts_list = client.get("/grades", params={"student_id": s1["id"], "debts_only": True}).json()
    assert len(debts_list) == 1

    stats = client.get(f"/groups/{s1['group_id']}/stats")
    assert stats.status_code == 200
    assert stats.json()["students_count"] == 1
    assert stats.json()["active_debts"] == 0
    assert stats.json()["average_gpa"] == 4.5
    assert client.get("/groups/99999/stats").status_code == 404
