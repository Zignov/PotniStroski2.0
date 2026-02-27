from pydantic import BaseModel, Field


class VehicleCreate(BaseModel):
    make_model: str = Field(..., min_length=1)
    registration: str | None = None


class VehicleResponse(BaseModel):
    id: int
    make_model: str
    registration: str | None

    model_config = {"from_attributes": True}