GOOD = {"stress_level": 3, "fatigue_level": 3, "emotional_state": 3, "workload_level": 3}


def test_health_checks_database(client):
    assert client.get("/api/health").json()["database"] == "connected"


def test_register_and_login(client, make_user):
    headers, user = make_user()
    assert user["role"] == "colaborador"
    me = client.get("/api/auth/me", headers=headers)
    assert me.status_code == 200 and me.json()["email"] == "ana@example.com"


def test_register_ignores_role_field(client):
    r = client.post(
        "/api/auth/register",
        json={"email": "x@example.com", "password": "password123", "full_name": "X", "role": "admin"},
    )
    assert r.status_code == 201
    assert r.json()["role"] == "colaborador"


def test_register_rejects_short_password_and_duplicates(client, make_user):
    short = client.post(
        "/api/auth/register",
        json={"email": "s@example.com", "password": "short", "full_name": "S"},
    )
    assert short.status_code == 422
    make_user("dup@example.com")
    dup = client.post(
        "/api/auth/register",
        json={"email": "dup@example.com", "password": "password123", "full_name": "D"},
    )
    assert dup.status_code == 400


def test_wrong_password_and_bad_token(client, make_user):
    make_user()
    bad = client.post("/api/auth/login", data={"username": "ana@example.com", "password": "nope"})
    assert bad.status_code == 401
    assert client.get("/api/auth/me", headers={"Authorization": "Bearer garbage"}).status_code == 401


def test_questionnaire_valid_and_history(client, make_user):
    headers, _ = make_user()
    r = client.post("/api/wellness/questionnaire", json=GOOD, headers=headers)
    assert r.status_code == 201
    assert r.json()["risk_category"] == "medio"
    history = client.get("/api/wellness/questionnaire/history", headers=headers).json()
    assert len(history) == 1 and history[0]["stress_level"] == 3


def test_questionnaire_out_of_range(client, make_user):
    headers, _ = make_user()
    for bad in (0, 6):
        r = client.post("/api/wellness/questionnaire", json={**GOOD, "stress_level": bad}, headers=headers)
        assert r.status_code == 422


def test_questionnaire_only_once_per_day(client, make_user):
    headers, _ = make_user()
    assert client.post("/api/wellness/questionnaire", json=GOOD, headers=headers).status_code == 201
    again = client.post("/api/wellness/questionnaire", json=GOOD, headers=headers)
    assert again.status_code == 400


def test_analytics_forbidden_for_collaborator(client, make_user):
    headers, _ = make_user()
    assert client.get("/api/analytics/dashboard", headers=headers).status_code == 403
    assert client.get("/api/reports/wellness-summary", headers=headers).status_code == 403


HIGH = {"stress_level": 5, "fatigue_level": 5, "workload_level": 5, "emotional_state": 1}


def test_analytics_counts_distinct_users(client, make_user, coordinator_headers):
    for i in range(5):
        h, _ = make_user(f"u{i}@example.com")
        client.post("/api/wellness/questionnaire", json=HIGH if i == 0 else GOOD, headers=h)
    m = client.get("/api/analytics/dashboard", headers=coordinator_headers).json()
    # only collaborators count as monitored employees (the coordinator is excluded)
    assert m["active_today"] == 5 and m["high_risk_users"] == 1 and m["total_users"] == 5
    assert m["insufficient_data"] is False
    t = client.get("/api/analytics/trend", headers=coordinator_headers).json()
    assert t["risk_distribution"] == {"bajo": 0, "medio": 4, "alto": 1}
    assert t["trend"][-1]["responses"] == 5


def test_small_groups_are_hidden(client, make_user, coordinator_headers):
    for i in range(2):
        h, _ = make_user(f"s{i}@example.com")
        client.post("/api/wellness/questionnaire", json=GOOD, headers=h)
    m = client.get("/api/analytics/dashboard", headers=coordinator_headers).json()
    assert m["insufficient_data"] is True and m["average_stress"] is None and m["high_risk_users"] is None
    t = client.get("/api/analytics/trend", headers=coordinator_headers).json()
    assert t["trend"] == [] and t["risk_distribution"] == {"bajo": 0, "medio": 0, "alto": 0}


def test_admin_cannot_see_health_analytics(client, admin_headers):
    assert client.get("/api/analytics/dashboard", headers=admin_headers).status_code == 403
    assert client.get("/api/analytics/trend", headers=admin_headers).status_code == 403


def test_admin_lists_and_deactivates_users(client, make_user, admin_headers):
    _, user = make_user("e@example.com")
    users = client.get("/api/users", headers=admin_headers)
    assert users.status_code == 200 and len(users.json()) == 2
    off = client.patch(f"/api/users/{user['id']}/status", json={"is_active": False}, headers=admin_headers)
    assert off.json()["is_active"] is False
    login = client.post("/api/auth/login", data={"username": "e@example.com", "password": "password123"})
    assert login.status_code == 403


def test_collaborator_cannot_list_users(client, make_user):
    headers, _ = make_user()
    assert client.get("/api/users", headers=headers).status_code == 403


def test_break_flow_summary_and_points(client, make_user):
    headers, _ = make_user()
    b = client.post("/api/wellness/breaks", json={"break_type": "respiracion", "duration_minutes": 5}, headers=headers).json()
    s = client.get("/api/wellness/summary", headers=headers).json()
    assert s["breaks_today"] == 1 and s["breaks_completed_today"] == 0 and s["answered_today"] is False
    done = client.post(f"/api/wellness/breaks/{b['id']}/complete", headers=headers)
    assert done.status_code == 200 and done.json()["completed"] is True
    assert client.post(f"/api/wellness/breaks/{b['id']}/complete", headers=headers).status_code == 400
    client.post("/api/wellness/questionnaire", json=GOOD, headers=headers)
    g = client.get("/api/gamification/profile", headers=headers).json()
    assert g["total_points"] == 15 and g["level"] == 1
    assert {x["id"] for x in g["badges"]} == {"first_checkin", "first_break"}


def test_cannot_complete_someone_elses_break(client, make_user):
    h1, _ = make_user("one@example.com")
    h2, _ = make_user("two@example.com")
    b = client.post("/api/wellness/breaks", json={"break_type": "visual"}, headers=h1).json()
    assert client.post(f"/api/wellness/breaks/{b['id']}/complete", headers=h2).status_code == 404


def test_only_admin_changes_roles(client, make_user, admin_headers):
    headers, user = make_user("c@example.com")
    assert client.patch(f"/api/users/{user['id']}/role", json={"role": "gerente"}, headers=headers).status_code == 403
    ok = client.patch(f"/api/users/{user['id']}/role", json={"role": "gerente"}, headers=admin_headers)
    assert ok.status_code == 200 and ok.json()["role"] == "gerente"
    bad = client.patch(f"/api/users/{user['id']}/role", json={"role": "superman"}, headers=admin_headers)
    assert bad.status_code == 422


def test_schedule_break_validation(client, make_user):
    headers, _ = make_user()
    ok = client.post("/api/wellness/breaks", json={"break_type": "visual", "duration_minutes": 10}, headers=headers)
    assert ok.status_code == 201
    bad = client.post("/api/wellness/breaks", json={"break_type": "visual", "duration_minutes": 99}, headers=headers)
    assert bad.status_code == 422
