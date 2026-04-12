from concurrent.futures import ThreadPoolExecutor
from typing import Optional

from fastapi import APIRouter, HTTPException, Query

from app.services.wandb_client import (
    get_all_runs,
    get_run,
    get_run_metrics,
    get_run_system_metrics,
)

router = APIRouter(prefix="/runs", tags=["runs"])


@router.get("", summary="List all runs with optional filters")
def list_runs(
    gpu: Optional[str] = Query(None, description="GPU name partial match, e.g. 'RTX 4090'"),
    status: Optional[str] = Query(None, description="Run state: finished | running | failed | crashed"),
    date_from: Optional[str] = Query(None, description="ISO 8601 lower bound, e.g. 2024-01-01"),
    date_to: Optional[str] = Query(None, description="ISO 8601 upper bound, e.g. 2024-12-31"),
    command_contains: Optional[str] = Query(None, description="Substring search in the training command"),
) -> list[dict]:
    runs = get_all_runs()

    if gpu:
        runs = [r for r in runs if r.get("gpu") and gpu.lower() in r["gpu"].lower()]
    if status:
        runs = [r for r in runs if r.get("state") == status]
    if date_from:
        runs = [r for r in runs if r.get("created_at") and r["created_at"] >= date_from]
    if date_to:
        runs = [r for r in runs if r.get("created_at") and r["created_at"] <= date_to + "T23:59:59"]
    if command_contains:
        runs = [
            r for r in runs
            if r.get("command") and command_contains.lower() in r["command"].lower()
        ]

    return runs


# NOTE: /gpus and /compare/metrics must be declared BEFORE /{run_id} so
# FastAPI doesn't capture those literal strings as a run_id path parameter.
@router.get("/gpus", summary="Return all unique GPU names found across runs")
def list_gpus() -> list[str]:
    runs = get_all_runs()
    return sorted({r["gpu"] for r in runs if r.get("gpu")})


@router.get("/compare/metrics", summary="Fetch metrics for multiple runs at once")
def compare_metrics(
    ids: str = Query(..., description="Comma-separated run IDs"),
) -> dict[str, list[dict]]:
    """Returns {run_id: [history rows]} for each requested run ID, fetched in parallel."""
    run_ids = [rid.strip() for rid in ids.split(",") if rid.strip()]
    if not run_ids:
        raise HTTPException(status_code=422, detail="At least one run ID required")

    def fetch(run_id: str) -> tuple[str, list[dict]]:
        return run_id, get_run_metrics(run_id)

    with ThreadPoolExecutor(max_workers=min(len(run_ids), 8)) as pool:
        results = dict(pool.map(lambda r: fetch(r), run_ids))

    return results


@router.get("/{run_id}", summary="Single run by ID")
def get_run_by_id(run_id: str) -> dict:
    run = get_run(run_id)
    if run is None:
        raise HTTPException(status_code=404, detail=f"Run '{run_id}' not found")
    return run


@router.get("/{run_id}/metrics", summary="Training metric history (loss curves etc.)")
def run_metrics(run_id: str) -> list[dict]:
    return get_run_metrics(run_id)


@router.get("/{run_id}/system", summary="System metric history (GPU utilisation etc.)")
def run_system_metrics(run_id: str) -> list[dict]:
    return get_run_system_metrics(run_id)
