from aioracleplatformhub.postgres import SCHEMA_SQL
from aioracleplatformhub.storage import build_storage_from_env
from aioracleplatformhub.store import WorkflowStore


def test_default_storage_backend_remains_file_backed(monkeypatch) -> None:
    monkeypatch.delenv("AIORACLE_POSTGRES_DSN", raising=False)
    monkeypatch.delenv("DATABASE_URL", raising=False)

    storage = build_storage_from_env()

    assert storage.backend == "file"
    assert isinstance(storage.workflow_store, WorkflowStore)


def test_postgres_schema_covers_transactional_runtime_records() -> None:
    assert "CREATE TABLE IF NOT EXISTS workflow_records" in SCHEMA_SQL
    assert "idempotency_key TEXT UNIQUE" in SCHEMA_SQL
    assert "CREATE TABLE IF NOT EXISTS audit_events" in SCHEMA_SQL
    assert "CREATE TABLE IF NOT EXISTS event_records" in SCHEMA_SQL
    assert "idx_event_records_stream_at" in SCHEMA_SQL
