from pydantic import BaseModel, Field
from fastapi import APIRouter, HTTPException

from app.services.distance_service import (
    calculate_route_data,
    DistanceServiceError,
)

router = APIRouter(prefix="/distance", tags=["Distance"])


class DistanceRequest(BaseModel):
    origin: str = Field(..., min_length=1)
    destination: str = Field(..., min_length=1)
    round_trip: bool = False


class DistanceResponse(BaseModel):
    origin: str
    destination: str
    round_trip: bool
    kilometers: float
    duration_minutes: int


@router.post("/calculate", response_model=DistanceResponse)
async def calculate_distance(payload: DistanceRequest):
    try:
        kilometers, duration_minutes = await calculate_route_data(
            origin=payload.origin,
            destination=payload.destination,
            round_trip=payload.round_trip,
        )
        return DistanceResponse(
            origin=payload.origin,
            destination=payload.destination,
            round_trip=payload.round_trip,
            kilometers=kilometers,
            duration_minutes=duration_minutes,
        )
    except DistanceServiceError as error:
        raise HTTPException(status_code=400, detail=str(error))