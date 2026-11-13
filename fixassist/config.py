from __future__ import annotations
import os
from dataclasses import dataclass, field
from pathlib import Path
import yaml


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
    results_dir: str = "results"
    llm: LLMConfig = field(default_factory=LLMConfig)

    @classmethod
    def load(cls, path: str | Path) -> "Config":
        d = yaml.safe_load(os.path.expandvars(Path(path).read_text()))   # cho phép ${VAR} trong yaml
        d["llm"] = LLMConfig(**d.get("llm", {}))
        return cls(**d)
