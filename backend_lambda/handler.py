from mangum import Mangum

from backend.app import app
from backend.core.config import get_settings


settings = get_settings()

if (
    settings.environment == "local"
    or settings.auth_mode != "entra"
):
    raise RuntimeError(
        "Deployed Lambda requires Entra authentication."
    )


handler = Mangum(
    app,
    lifespan="off",
)