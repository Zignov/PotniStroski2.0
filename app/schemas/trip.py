from datetime import date, time
from pydantic import BaseModel, Field

from app.config import DEFAULT_REIMBURSEMENT_RATE


class TripCreate(BaseModel):
    trip_date: date
    departure_time: time

    purpose: str = Field(..., min_length=1)

    origin: str = Field(..., min_length=1)
    destination: str = Field(..., min_length=1)
    route_text: str | None = None

    is_round_trip: bool = False

    kilometers: float = Field(..., gt=0)
    estimated_duration_minutes: int = Field(default=0, ge=0)

    reimbursement_rate: float = Field(default=DEFAULT_REIMBURSEMENT_RATE, gt=0)

    employee_id: int
    vehicle_id: int | None = None


class TripUpdate(BaseModel):
    trip_date: date
    departure_time: time

    purpose: str = Field(..., min_length=1)

    origin: str = Field(..., min_length=1)
    destination: str = Field(..., min_length=1)
    route_text: str | None = None

    is_round_trip: bool = False

    kilometers: float = Field(..., gt=0)
    estimated_duration_minutes: int = Field(default=0, ge=0)

    reimbursement_rate: float = Field(default=0.43, gt=0)

    employee_id: int
    vehicle_id: int | None = None


class TripResponse(BaseModel):
    id: int

    trip_date: date
    departure_time: time

    purpose: str

    origin: str
    destination: str
    route_text: str | None

    is_round_trip: bool

    kilometers: float
    estimated_duration_minutes: int

    reimbursement_rate: float
    reimbursement_amount: float

    employee_id: int
    vehicle_id: int | None

    model_config = {"from_attributes": True}