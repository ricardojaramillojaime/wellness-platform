from datetime import datetime, time

GOOD = {"stress_level": 3, "fatigue_level": 3, "emotional_state": 3, "workload_level": 3}
HIGH = {"stress_level": 5, "fatigue_level": 5, "workload_level": 5, "emotional_state": 1}
PULSE = {"q1": 4, "q2": 3, "q3": 5, "q4": 2, "q5": 4}


# --- Consent (Ley 1581) -----------------------------------------------------

def test_questionnaire_and_pulse_require_consent(client, make_user):
    headers, _ = make_user(consent=False)
    r = client.post("/api/wellness/questionnaire", json=GOOD, headers=headers)
    assert r.status_code == 403 and r.json()["detail"] == "consent_required"
    assert client.post("/api/wellness/pulse", json=PULSE, headers=headers).status_code == 403
    client.post("/api/privacy/consent", json={"granted": True}, headers=headers)
    assert client.post("/api/wellness/questionnaire", json=GOOD, headers=headers).status_code == 201


def test_revoking_consent_blocks_again(client, make_user):
    headers, _ = make_user()
    client.post("/api/privacy/consent", json={"granted": False}, headers=headers)
    assert client.get("/api/privacy/consent", headers=headers).json()["granted"] is False
    assert client.post("/api/wellness/questionnaire", json=GOOD, headers=headers).status_code == 403


def test_export_and_delete_my_data(client, make_user):
    headers, _ = make_user()
    client.post("/api/wellness/questionnaire", json=HIGH, headers=headers)
    client.post("/api/wellness/pulse", json=PULSE, headers=headers)
    export = client.get("/api/privacy/export", headers=headers).json()
    assert len(export["questionnaires"]) == 1 and export["weekly_pulses"][0]["wellbeing_pct"] == 72
    assert len(export["alerts"]) == 1

    deleted = client.delete("/api/privacy/data", headers=headers).json()["deleted"]
    assert deleted["questionnaires"] == 1 and deleted["alerts"] == 1
    assert client.get("/api/wellness/questionnaire/history", headers=headers).json() == []
    assert client.get("/api/privacy/consent", headers=headers).json()["granted"] is False


# --- WHO-5 pulse -------------------------------------------------------------

def test_pulse_score_and_one_per_week(client, make_user):
    headers, _ = make_user()
    r = client.post("/api/wellness/pulse", json=PULSE, headers=headers)
    assert r.status_code == 201 and r.json()["score_pct"] == 72  # raw 18 * 4
    assert client.post("/api/wellness/pulse", json=PULSE, headers=headers).status_code == 400
    assert client.post("/api/wellness/pulse", json={**PULSE, "q1": 6}, headers=headers).status_code == 422
    latest = client.get("/api/wellness/pulse/latest", headers=headers).json()
    assert latest["answered_this_week"] is True and len(latest["items"]) == 5


# --- SST cases and audit trail ---------------------------------------------

def test_high_risk_opens_case_and_sst_manages_it(client, make_user, headers_for_role, admin_headers):
    emp, _ = make_user("worker@example.com")
    client.post("/api/wellness/questionnaire", json=HIGH, headers=emp)
    sst = headers_for_role("profesional_sst")

    cases = client.get("/api/sst/cases", headers=sst).json()
    assert len(cases) == 1 and cases[0]["severity"] == "alta" and cases[0]["status"] == "abierta"

    upd = client.patch(
        f"/api/sst/cases/{cases[0]['id']}", json={"status": "seguimiento", "note": "Llamada realizada"}, headers=sst
    )
    assert upd.status_code == 200 and upd.json()["status"] == "seguimiento"

    audit = client.get("/api/audit", headers=admin_headers).json()
    actions = {a["action"] for a in audit}
    assert {"sst.cases.list", "sst.case.update", "consent.granted"} <= actions
    assert all("Llamada" not in str(a) for a in audit)  # the note is never copied into the audit trail


def test_only_sst_sees_cases(client, make_user, coordinator_headers, admin_headers):
    emp, _ = make_user("w2@example.com")
    client.post("/api/wellness/questionnaire", json=HIGH, headers=emp)
    for h in (emp, coordinator_headers, admin_headers):
        assert client.get("/api/sst/cases", headers=h).status_code == 403
    assert client.get("/api/audit", headers=coordinator_headers).status_code == 403


def test_three_consecutive_medium_days_open_a_trend_alert(client, make_user):
    from app.database import SessionLocal
    from app.models import DailyQuestionnaire, User
    from datetime import timedelta

    headers, user = make_user("trend@example.com")
    db = SessionLocal()
    uid = db.query(User).filter(User.email == "trend@example.com").first().id
    for days_ago in (2, 1):
        day = datetime.utcnow().date() - timedelta(days=days_ago)
        db.add(
            DailyQuestionnaire(
                user_id=uid, stress_level=4, fatigue_level=3, emotional_state=3, workload_level=3,
                risk_score=50, risk_category="medio", completed_at=datetime.combine(day, time(9, 0)),
            )
        )
    db.commit()
    db.close()
    client.post("/api/wellness/questionnaire", json=GOOD, headers=headers)  # medium today
    export = client.get("/api/privacy/export", headers=headers).json()
    assert [a["type"] for a in export["alerts"]] == ["tendencia_riesgo"]


# --- Shifts (Ley 2101 / Ley 2191) -----------------------------------------

def _week(start="08:00", end="17:00", days=range(5)):
    return {"days": [{"weekday": d, "start": start, "end": end} for d in days]}


def test_shift_hours_and_42h_limit(client, make_user, coordinator_headers):
    _, emp = make_user("shift@example.com")
    ok = client.put(f"/api/shifts/{emp['id']}", json=_week(), headers=coordinator_headers)
    assert ok.status_code == 200 and ok.json()["weekly_hours"] == 45 and ok.json()["over_limit"] is True
    ok = client.put(f"/api/shifts/{emp['id']}", json=_week(end="16:00"), headers=coordinator_headers)
    assert ok.json()["weekly_hours"] == 40 and ok.json()["over_limit"] is False

    team = client.get("/api/shifts/team", headers=coordinator_headers).json()
    assert team[0]["weekly_hours"] == 40
    comp = client.get("/api/analytics/compliance", headers=coordinator_headers).json()
    assert comp["shifts_defined"] == 1 and comp["shifts_over_limit"] == 0


def test_overnight_shift_counts_across_midnight(client, make_user, coordinator_headers):
    _, emp = make_user("night@example.com")
    r = client.put(f"/api/shifts/{emp['id']}", json=_week("22:00", "06:00", range(5)), headers=coordinator_headers)
    assert r.json()["weekly_hours"] == 40


def test_shift_validation_and_permissions(client, make_user, coordinator_headers):
    headers, emp = make_user("perm@example.com")
    assert client.put(f"/api/shifts/{emp['id']}", json=_week(), headers=headers).status_code == 403
    dup = {"days": [{"weekday": 0, "start": "08:00", "end": "12:00"}, {"weekday": 0, "start": "13:00", "end": "17:00"}]}
    assert client.put(f"/api/shifts/{emp['id']}", json=dup, headers=coordinator_headers).status_code == 422
    assert client.put(f"/api/shifts/{emp['id']}", json=_week("08:00", "08:00"), headers=coordinator_headers).status_code == 422
    assert client.put(f"/api/shifts/{emp['id']}", json=_week("25:00", "08:00"), headers=coordinator_headers).status_code == 422
    assert client.get("/api/shifts/me", headers=headers).json()["weekly_hours"] == 0


# --- Compliance panel and PDF -----------------------------------------------

def test_compliance_metrics_and_roles(client, make_user, coordinator_headers, admin_headers):
    h, _ = make_user("c1@example.com")
    make_user("c2@example.com", consent=False)
    b = client.post("/api/wellness/breaks", json={"break_type": "voz", "duration_minutes": 5}, headers=h).json()
    client.post(f"/api/wellness/breaks/{b['id']}/complete", headers=h)
    m = client.get("/api/analytics/compliance", headers=coordinator_headers).json()
    assert m["employees"] == 2 and m["consent_pct"] == 50 and m["breaks_done_7d"] == 1
    assert client.get("/api/analytics/compliance", headers=admin_headers).status_code == 200
    assert client.get("/api/analytics/compliance", headers=h).status_code == 403


def test_pdf_report(client, coordinator_headers, admin_headers, make_user):
    r = client.get("/api/reports/wellness-summary.pdf", headers=coordinator_headers)
    assert r.status_code == 200 and r.headers["content-type"] == "application/pdf"
    assert r.content.startswith(b"%PDF")
    assert client.get("/api/reports/wellness-summary.pdf", headers=admin_headers).status_code == 403


def test_new_pause_types_and_sst_role(client, make_user, admin_headers):
    headers, user = make_user("pause@example.com")
    for t in ("voz", "auditiva", "munecas"):
        assert client.post("/api/wellness/breaks", json={"break_type": t, "duration_minutes": 5}, headers=headers).status_code == 201
    r = client.patch(f"/api/users/{user['id']}/role", json={"role": "profesional_sst"}, headers=admin_headers)
    assert r.status_code == 200 and r.json()["role"] == "profesional_sst"
