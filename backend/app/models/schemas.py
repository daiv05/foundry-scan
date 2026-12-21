from __future__ import annotations
from typing import Any
from pydantic import BaseModel, Field, field_validator

from app.security import (
    MAX_RESPONSE_TEXT,
    OPPORTUNITY_STATUSES,
    validate_scan_config,
)


# ── Scans ────────────────────────────────────────────────────────────────────

class ScanCreate(BaseModel):
    config: dict[str, Any] = {}

    @field_validator("config")
    @classmethod
    def _validate_config(cls, value: dict[str, Any]) -> dict[str, Any]:
        return validate_scan_config(value)


class ScanResponse(BaseModel):
    id: str
    status: str = "pending"
    archived: bool = False
    config: dict[str, Any] | None = None
    prompt_text: str | None = None
    prompt_tokens_est: int | None = None
    llm_response_raw: str | None = None
    llm_used: str | None = None
    started_at: str | None = None
    processed_at: str | None = None
    submitted_at: str | None = None
    completed_at: str | None = None
    error_message: str | None = None
    created: str = ""
    updated: str = ""


class ScanArchive(BaseModel):
    archived: bool


class ScanStatus(BaseModel):
    id: str
    status: str
    error_message: str | None = None


# ── Opportunities ─────────────────────────────────────────────────────────────

class OpportunityResponse(BaseModel):
    id: str
    scan: str
    rank: int | None = None
    score: float | None = None
    name: str | None = None
    problem: str | None = None
    evidence: str | list[Any] | None = None
    scoring: dict[str, Any] | None = None
    target_user: str | None = None
    mvp_features: list[str] | None = None
    monetization: str | None = None
    build_time: str | None = None
    reasoning: str | None = None
    user_status: str = "new"
    notes: str | None = None
    created: str = ""
    updated: str = ""


class OpportunityUpdate(BaseModel):
    user_status: str | None = None
    notes: str | None = Field(default=None, max_length=20_000)

    @field_validator("user_status")
    @classmethod
    def _validate_status(cls, value: str | None) -> str | None:
        if value is not None and value not in OPPORTUNITY_STATUSES:
            raise ValueError("invalid user_status")
        return value


# ── LLM Response ──────────────────────────────────────────────────────────────

class LLMResponseInput(BaseModel):
    response_text: str = Field(max_length=MAX_RESPONSE_TEXT)
    llm_used: str | None = Field(default=None, max_length=100)


# ── Scan Configs ──────────────────────────────────────────────────────────────

class ScanConfigCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    config: dict[str, Any] = {}
    is_default: bool = False

    @field_validator("config")
    @classmethod
    def _validate_config(cls, value: dict[str, Any]) -> dict[str, Any]:
        return validate_scan_config(value)


class ScanConfigResponse(BaseModel):
    id: str
    name: str
    config: dict[str, Any] = {}
    is_default: bool = False
    created: str = ""
    updated: str = ""
