from __future__ import annotations
import os, re
from dataclasses import dataclass, field
from pathlib import Path
import yaml

_VAR = re.compile(r"\$\{(\w+)(?::-([^}]*))?\}")


def expand_env(text: str) -> str:
    """`${VAR}` / `${VAR:-mặc định}` như shell: biến chưa set hoặc rỗng → mặc định; không có mặc định → giữ nguyên."""
    return _VAR.sub(lambda m: os.environ.get(m[1]) or (m[2] if m[2] is not None else m[0]), text)


@dataclass
class LLMConfig:
    provider: str = "openai"          # "openai" (mọi endpoint OpenAI-compatible) | "anthropic"
    base_url: str = "https://api.openai.com/v1"
    model: str = "gpt-4o-mini"
    api_key_env: str = "FIXASSIST_LLM_KEY"
    temperature: float = 0.2
    max_tokens: int = 4096
    reasoning_effort: str = ""        # "" = mặc định của model; "low" ≈ tắt thinking (mode agentic, endpoint hỗ trợ)

    @property
    def api_key(self) -> str:
        return os.environ.get(self.api_key_env, "")


@dataclass
class Config:
    repo: str
    test_cmd: str                       # có {tests} để thay danh sách file test
    bugs_dir: str
    python: str = "python"
    scope_dirs: list[str] = field(default_factory=list)
    timeout: int = 300
    max_attempts: int = 3
    gate2_feedback: bool = True         # agentic: nhãn Cổng 2 HIGH/INCONCLUSIVE → quay lại fixer sinh lại (gate+feedback)
    # --- generalize (anti-overfit) ---
    validator_samples: int = 1          # >1: lấy ensemble k mẫu check, chốt chặn theo đa số (khử nhiễu + lọc check bịa)
    validator_temperature: float | None = None   # None = theo llm.temperature; đặt 0.0 cho validator ổn định khi k=1
    generalize_block: bool = True       # True: generalize property/differential được quyền lật proposed; False = chỉ advisory
    generalize_enabled: bool = True     # False: validator không sinh check generalize (tái lập pipeline trước generalize)
    results_dir: str = "results"
    llm: LLMConfig = field(default_factory=LLMConfig)

    @classmethod
    def load(cls, path: str | Path) -> "Config":
        d = yaml.safe_load(expand_env(Path(path).read_text()))
        d["llm"] = LLMConfig(**d.get("llm", {}))
        cfg = cls(**d)
        if os.environ.get("FIXASSIST_NO_GENERALIZE"):   # tắt generalize cho thí nghiệm tái lập pipeline cũ
            cfg.generalize_enabled = False
        return cfg
