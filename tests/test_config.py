from fixassist.config import Config, expand_env


def test_expand_env_default(monkeypatch):
    monkeypatch.delenv("FA_X", raising=False)
    assert expand_env("${FA_X:-a/b} ${FA_X}") == "a/b ${FA_X}"
    monkeypatch.setenv("FA_X", "set")
    assert expand_env("${FA_X:-a/b} ${FA_X}") == "set set"
    monkeypatch.setenv("FA_X", "")
    assert expand_env("${FA_X:-a/b}") == "a/b"                     # rỗng → mặc định, như shell


def test_proxy_config_runs_without_env(monkeypatch):
    for v in ("BASE_URL", "MODEL"):
        monkeypatch.delenv(v, raising=False)
    llm = Config.load("configs/proxy.yaml").llm
    assert llm.base_url.startswith("https://") and llm.model and "$" not in llm.model
