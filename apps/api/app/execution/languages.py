"""Language registry and default Section 7 execution limits for Judge0."""

import os
from dataclasses import dataclass
from typing import Literal

LanguageId = Literal["java", "python", "cpp"]

DEFAULT_JUDGE0_IDS: dict[LanguageId, int] = {
    "java": 62,
    "python": 71,
    "cpp": 54,
}

DEFAULT_EXECUTION_LIMITS: dict[str, float | int | bool] = {
    "cpu_time_limit": 2.0,
    "wall_time_limit": 15.0,
    "memory_limit_kb": 256_000,
    "max_file_size_kb": 4096,
    "max_processes_and_or_threads": 60,
    "enable_network": False,
}


@dataclass(frozen=True)
class LanguageSpec:
    id: LanguageId
    judge0_id: int
    source_filename: str


def get_language_spec(language: str) -> LanguageSpec:
    """Resolve a supported language to its Judge0 language ID (env-overridable)."""
    if language not in DEFAULT_JUDGE0_IDS:
        raise ValueError(f"Unsupported execution language: {language}")

    lang_key: LanguageId = language  # type: ignore[assignment]
    env_name = f"JUDGE0_LANG_{lang_key.upper()}"
    override = os.getenv(env_name)
    judge0_id = int(override) if override else DEFAULT_JUDGE0_IDS[lang_key]

    filenames: dict[LanguageId, str] = {
        "java": "Main.java",
        "python": "main.py",
        "cpp": "main.cpp",
    }
    return LanguageSpec(id=lang_key, judge0_id=judge0_id, source_filename=filenames[lang_key])

