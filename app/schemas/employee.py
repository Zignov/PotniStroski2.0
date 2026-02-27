from pydantic import BaseModel, Field


class EmployeeCreate(BaseModel):
    full_name: str = Field(..., min_length=1)
    address: str | None = None
    city: str | None = None


class EmployeeResponse(BaseModel):
    id: int
    full_name: str
    address: str | None
    city: str | None

    model_config = {"from_attributes": True}