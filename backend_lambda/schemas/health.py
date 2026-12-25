from pydantic import BaseModel


class AgentHealth(BaseModel):
    reachable: bool | None = None


class ExtractionHealth(BaseModel):
    available: bool | None = None


class StorageHealth(BaseModel):
    writable: bool | None = None


class HealthResponse(BaseModel):
    ok: bool
    agents: dict[str, AgentHealth]
    extraction: ExtractionHealth
    storage: StorageHealth
    models: dict[str, str | None]