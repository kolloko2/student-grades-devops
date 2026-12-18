def test_groups_students_disciplines_curriculum(client, auth_headers):
    group = client.post(
        "/groups",
        json={"code": "241-372", "faculty": "ФИТ", "admission_year": 2024},
        headers=auth_headers,
    )
    assert group.status_code == 201
    group_id = group.json()["id"]

    dup_group = client.post(
        "/groups",
        json={"code": "241-372", "faculty": "ФИТ", "admission_year": 2024},
        headers=auth_headers,
    )
    assert dup_group.status_code == 409

    student = client.post(
        "/students",
        json={"full_name": "Кодзаев Николай Петрович", "student_card": "MP-241372-09", "group_id": group_id},
        headers=auth_headers,
    )
    assert student.status_code == 201

    missing_grp = client.post(
        "/students",
        json={"full_name": "Неизвестный Студент", "student_card": "MP-999", "group_id": 999},
        headers=auth_headers,
    )
    assert missing_grp.status_code == 404

    disc = client.post(
        "/disciplines",
        json={"code": "DEVOPS-5", "title": "Методология и практики DevOps", "credits": 4},
        headers=auth_headers,
    )
    assert disc.status_code == 201
    disc_id = disc.json()["id"]

    cur = client.post(
        "/curriculum",
        json={"group_id": group_id, "discipline_id": disc_id, "semester": 5, "control_type": "exam"},
        headers=auth_headers,
    )
    assert cur.status_code == 201

    dup_cur = client.post(
        "/curriculum",
        json={"group_id": group_id, "discipline_id": disc_id, "semester": 5, "control_type": "exam"},
        headers=auth_headers,
    )
    assert dup_cur.status_code == 409

    assert len(client.get("/groups").json()) == 1
    assert len(client.get("/students", params={"group_id": group_id, "full_name": "Кодзаев"}).json()) == 1
    assert len(client.get("/disciplines").json()) == 1
    assert len(client.get("/curriculum", params={"group_id": group_id, "semester": 5}).json()) == 1
