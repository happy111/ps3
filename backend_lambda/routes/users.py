from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Request,
)

from backend_lambda.core.config import (
    Settings,
    get_settings,
)
from backend_lambda.core.identity import (
    DEMO_USERS,
    Principal,
    current_principal,
    is_local_demo,
)
from backend_lambda.schemas.users import (
    DemoUsersResponse,
    UserView,
)
from backend_lambda.services.users import (
    get_user_view,
)


router = APIRouter(tags=["Users"])


@router.get("/me", response_model=UserView)
def get_me(
    principal: Principal = Depends(current_principal),
) -> UserView:

    return get_user_view(principal)


@router.get(
    "/demo-users",
    response_model=DemoUsersResponse,
)
def list_demo_users(
    request: Request,
    settings: Settings = Depends(get_settings),
) -> DemoUsersResponse:

    if not is_local_demo(request, settings):
        raise HTTPException(
            status_code=404,
            detail="Not found",
        )

    return DemoUsersResponse(
        users=[
            get_user_view(principal)
            for principal in DEMO_USERS.values()
        ],
        note="Demo users are for local development only.",
    )