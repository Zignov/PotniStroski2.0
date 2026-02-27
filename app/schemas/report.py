from datetime import date
from pydantic import BaseModel


class MonthlyReportTrip(BaseModel):
    id: int
    trip_date: date
    purpose: str
    origin: str
    destination: str
    route_text: str | None
    kilometers: float
    reimbursement_rate: float
    reimbursement_amount: float
    vehicle_id: int | None

    model_config = {"from_attributes": True}


class MonthlyReportResponse(BaseModel):
    employee_id: int
    employee_name: str
    year: int
    month: int
    total_trips: int
    total_kilometers: float
    total_reimbursement: float
    trips: list[MonthlyReportTrip]