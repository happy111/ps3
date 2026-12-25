from fastapi import APIRouter, HTTPException

from backend_lambda.schemas.health import (
    AgentHealth,
    ExtractionHealth,
    StorageHealth,
    HealthResponse,
)


router = APIRouter(
    prefix="/health",
    tags=["Health"],
)


@router.get(
    "",
    response_model=HealthResponse,
    summary="Check application health",
)
def health_check(
    deep: bool = False,
) -> HealthResponse:

    if deep:
        raise HTTPException(
            status_code=501,
            detail="Deep health check is not implemented yet.",
        )

    return HealthResponse(
        ok=True,

        agents={
            "behavior_gap": AgentHealth(),
            "five_whys": AgentHealth(),
            "red_team": AgentHealth(),
        },

        extraction=ExtractionHealth(),

        storage=StorageHealth(),

        models={
            "behavior_gap": None,
            "five_whys": None,
            "red_team": None,
        },
    )