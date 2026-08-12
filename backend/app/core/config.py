import os
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Settings:
    app_name: str = "PO Agent API"
    cors_origins: list[str] = field(default_factory=lambda: ["http://localhost:3000"])
    llm_mode: str = field(default_factory=lambda: os.getenv("LLM_MODE", "mock"))
    llm_provider: str = field(default_factory=lambda: os.getenv("LLM_PROVIDER", "mock"))
    llm_api_key: str = field(default_factory=lambda: os.getenv("LLM_API_KEY", ""))
    llm_base_url: str = field(default_factory=lambda: os.getenv("LLM_BASE_URL", ""))
    llm_model: str = field(default_factory=lambda: os.getenv("LLM_MODEL", ""))
    llm_timeout_seconds: int = field(default_factory=lambda: int(os.getenv("LLM_TIMEOUT_SECONDS", "30")))
    github_token: str = field(default_factory=lambda: os.getenv("GITHUB_TOKEN", ""))
    github_repo_owner: str = field(default_factory=lambda: os.getenv("GITHUB_REPO_OWNER", ""))
    github_repo_name: str = field(default_factory=lambda: os.getenv("GITHUB_REPO_NAME", ""))
    github_timeout_seconds: int = field(default_factory=lambda: int(os.getenv("GITHUB_TIMEOUT_SECONDS", "10")))
    rag_data_dir: str = field(default_factory=lambda: os.getenv("RAG_DATA_DIR", "backend/app/data/rag_documents"))
    rag_index_path: str = field(default_factory=lambda: os.getenv("RAG_INDEX_PATH", "backend/app/data/rag_index.json"))
    metrics_store_path: str = field(default_factory=lambda: os.getenv("METRICS_STORE_PATH", "backend/app/data/metrics.json"))


settings = Settings()
