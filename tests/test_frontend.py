import json
from pathlib import Path

from fastapi.testclient import TestClient

from api.main import create_app
from scripts.build_frontend_stats import build_stats

ROOT = Path(__file__).resolve().parents[1]


def test_frontend_routes() -> None:
    with TestClient(create_app(ROOT / "artifacts")) as client:
        page = client.get("/")
        assert page.status_code == 200
        assert page.headers["content-type"].startswith("text/html")
        assert "<h1>LoanGuard</h1>" in page.text
        for path in ("/static/app.js", "/static/styles.css", "/static/stats.json", "/docs"):
            assert client.get(path).status_code == 200
        assert client.get("/health").json()["model_loaded"] is True
        assert "/" not in client.get("/openapi.json").json()["paths"]


def test_frontend_stats_match_saved_reports() -> None:
    saved = json.loads((ROOT / "frontend/stats.json").read_text(encoding="utf-8"))
    assert saved == build_stats(ROOT / "reports"), "Run python scripts/build_frontend_stats.py"


def test_frontend_presets_match_checked_in_examples() -> None:
    js = (ROOT / "frontend/app.js").read_text(encoding="utf-8")
    presets, _ = json.JSONDecoder().raw_decode(js.split("const presets = ", 1)[1])
    for name, example in {"high": "flag", "low": "no_flag"}.items():
        assert presets[name] == json.loads((ROOT / f"examples/{example}.json").read_text())
