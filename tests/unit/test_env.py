from zabavytranslator.env import get_env


def test_get_env_returns_value(monkeypatch):
    monkeypatch.setenv("ZABAVY_TEST_ENV", "value")
    assert get_env("ZABAVY_TEST_ENV") == "value"


def test_get_env_returns_default_when_missing(monkeypatch):
    monkeypatch.delenv("ZABAVY_TEST_ENV_MISSING", raising=False)
    assert get_env("ZABAVY_TEST_ENV_MISSING", "fallback") == "fallback"


def test_get_env_returns_none_when_missing_without_default(monkeypatch):
    monkeypatch.delenv("ZABAVY_TEST_ENV_NONE", raising=False)
    assert get_env("ZABAVY_TEST_ENV_NONE") is None
