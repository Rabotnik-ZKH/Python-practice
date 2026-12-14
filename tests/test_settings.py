import pytest

from src.settings import DB_ENV_VARS, require_db_settings

def _clear_db_env(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in DB_ENV_VARS:
        monkeypatch.delenv(name, raising=False)

def test_require_db_settings_returns_all_variables(monkeypatch: pytest.MonkeyPatch) -> None:
    _clear_db_env(monkeypatch)
    expected = {name: f"value-{name}" for name in DB_ENV_VARS}
    for name, value in expected.items():
        monkeypatch.setenv(name, value)
    called = False

    def load_dotenv() -> None:
        nonlocal called
        called = True

    monkeypatch.setattr("src.settings.load_dotenv", load_dotenv)

    assert require_db_settings() == expected
    assert called is True

def test_require_db_settings_missing_variable_names_it(monkeypatch: pytest.MonkeyPatch) -> None:
    _clear_db_env(monkeypatch)
    monkeypatch.setattr("src.settings.load_dotenv", lambda: None)
    for name in DB_ENV_VARS:
        if name != "DB_NAME":
            monkeypatch.setenv(name, "set")

    with pytest.raises(RuntimeError, match="DB_NAME"):
        require_db_settings()

def test_require_db_settings_empty_string_is_missing(monkeypatch: pytest.MonkeyPatch) -> None:
    _clear_db_env(monkeypatch)
    monkeypatch.setattr("src.settings.load_dotenv", lambda: None)
    for name in DB_ENV_VARS:
        monkeypatch.setenv(name, "set")
    monkeypatch.setenv("DB_PORT", "")

    with pytest.raises(RuntimeError, match="DB_PORT"):
        require_db_settings()
