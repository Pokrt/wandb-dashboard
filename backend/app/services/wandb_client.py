"""
W&B public API wrapper with simple in-memory TTL cache.
All heavy API calls are in sync functions — FastAPI runs them in a thread pool.
"""

import math
import time
from typing import Any

import wandb

from app.config import settings

# ── cache ─────────────────────────────────────────────────────────────────────
_cache: dict[str, Any] = {}
_cache_ts: dict[str, float] = {}


def _stale(key: str) -> bool:
    return key not in _cache_ts or (time.monotonic() - _cache_ts[key]) > settings.cache_ttl_seconds


def _set(key: str, value: Any) -> None:
    _cache[key] = value
    _cache_ts[key] = time.monotonic()


def _api() -> wandb.Api:
    return wandb.Api(api_key=settings.wandb_api_key)


def _project_path() -> str:
    return f"{settings.wandb_entity}/{settings.wandb_project}"


# ── serialisation helpers ─────────────────────────────────────────────────────

def _safe(v: Any) -> Any:
    """Return None for NaN/Inf floats so JSON serialisation never breaks."""
    if isinstance(v, float) and (math.isnan(v) or math.isinf(v)):
        return None
    return v


def _serialize_run(r: Any) -> dict:
    # GPU name — W&B logs it in run.metadata under 'gpu' or 'gpuType'
    gpu: str | None = None
    try:
        gpu = r.metadata.get("gpu") or r.metadata.get("gpuType") or r.metadata.get("gpu_type")
    except Exception:
        pass
    if not gpu:
        gpu = r.config.get("gpu") or r.config.get("gpu_name") or r.config.get("GPU")

    # Training command — reconstructed from metadata args array
    command: str | None = None
    try:
        args: list = r.metadata.get("args", [])
        if args:
            command = "python " + " ".join(str(a) for a in args)
    except Exception:
        pass
    if not command:
        command = r.config.get("command") or r.config.get("cmd")

    # Summary — strip internal _ keys and sanitise floats
    summary: dict = {}
    try:
        for k, v in r.summary.items():
            if not k.startswith("_"):
                summary[k] = _safe(v)
    except Exception:
        pass

    return {
        "id": r.id,
        "name": r.name,
        "display_name": r.display_name,
        "state": r.state,
        "created_at": r.created_at.isoformat() if hasattr(r.created_at, "isoformat") else r.created_at,
        "duration_secs": _safe(r.summary.get("_runtime")),
        "gpu": gpu,
        "command": command,
        "config": dict(r.config),
        "summary": summary,
        "tags": list(r.tags),
        "url": r.url,
    }


def _clean_records(df: Any) -> list[dict]:
    """Convert a wandb history DataFrame to a JSON-safe list of dicts."""
    records = []
    for row in df.to_dict(orient="records"):
        records.append({k: _safe(v) for k, v in row.items()})
    return records


# ── public interface ───────────────────────────────────────────────────────────

def get_all_runs() -> list[dict]:
    key = "all_runs"
    if _stale(key):
        api = _api()
        runs = api.runs(path=_project_path(), per_page=500, lazy=False)
        _set(key, [_serialize_run(r) for r in runs])
    return _cache[key]


def get_run(run_id: str) -> dict | None:
    return next((r for r in get_all_runs() if r["id"] == run_id), None)


def get_run_metrics(run_id: str) -> list[dict]:
    key = f"metrics:{run_id}"
    if _stale(key):
        run = _api().run(f"{_project_path()}/{run_id}")
        df = run.history(samples=1000)
        _set(key, _clean_records(df))
    return _cache[key]


def get_run_system_metrics(run_id: str) -> list[dict]:
    key = f"system:{run_id}"
    if _stale(key):
        try:
            run = _api().run(f"{_project_path()}/{run_id}")
            df = run.history(stream="system", samples=1000)
            _set(key, _clean_records(df))
        except Exception:
            _set(key, [])
    return _cache[key]
