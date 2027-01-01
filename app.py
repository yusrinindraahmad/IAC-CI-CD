import json
import pytest

# Sesuaikan import dengan struktur app/app.py & app/worker.py tim Anda
from app.app import create_app
from app.worker import classify_priority


@pytest.fixture
def client(monkeypatch):
    published = []

    def fake_publish(ticket: dict):
        published.append(ticket)

    app = create_app(
        publisher=fake_publish,
        vault_secrets={"bot_token": "dummy-token", "db_pass": "dummy-pass"},
    )
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        test_client.published_tickets = published  # type: ignore[attr-defined]
        yield test_client


def test_post_lapor_valid_returns_202_and_queues(client, capsys):
    payload = {
        "pelapor": "Budi",
        "kategori": "jaringan",
        "lokasi": "Lab 2",
        "deskripsi": "WiFi kampus down total",
    }
    res = client.post("/lapor", json=payload)
    assert res.status_code == 202

    body = res.get_json()
    assert "ticket_id" in body
    assert len(client.published_tickets) == 1  # type: ignore[attr-defined]

    # Cek JSON structured logging ke stdout
    captured = capsys.readouterr().out.strip().splitlines()
    assert captured, "Expected structured JSON log on stdout"
    last_log = json.loads(captured[-1])
    assert last_log.get("event") == "ticket_queued"
    assert "dummy-token" not in json.dumps(last_log)
    assert "dummy-pass" not in json.dumps(last_log)


def test_post_lapor_invalid_payload_returns_400(client):
    res = client.post("/lapor", json={"deskripsi": ""})
    assert res.status_code == 400


@pytest.mark.parametrize(
    ("deskripsi", "expected"),
    [
        ("Server utama mati total / down", "HIGH"),
        ("Printer lantai 2 agak lambat", "MEDIUM"),
        ("Request instalasi aplikasi tambahan", "LOW"),
    ],
)
def test_classify_priority(deskripsi, expected):
    assert classify_priority(deskripsi) == expected