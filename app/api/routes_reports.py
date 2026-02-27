from datetime import date
from io import BytesIO
from calendar import monthrange

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.employee import Employee
from app.models.trip import Trip
from app.models.vehicle import Vehicle
from app.schemas.report import MonthlyReportResponse, MonthlyReportTrip
from app.services.report_export_service import build_monthly_report_workbook
from app.config import DEFAULT_REIMBURSEMENT_RATE
from app.services.report_export_service import (
    build_monthly_report_workbook,
    build_yearly_report_workbook,
)

router = APIRouter(prefix="/reports", tags=["Reports"])


@router.get("/monthly", response_model=MonthlyReportResponse)
def get_monthly_report(
    employee_id: int = Query(..., gt=0),
    year: int = Query(..., ge=2000, le=2100),
    month: int = Query(..., ge=1, le=12),
    db: Session = Depends(get_db),
):
    employee = db.query(Employee).filter(Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")

    start_date = date(year, month, 1)
    end_date = date(year, month, monthrange(year, month)[1])

    trips = (
        db.query(Trip)
        .filter(Trip.employee_id == employee_id)
        .filter(Trip.trip_date >= start_date)
        .filter(Trip.trip_date <= end_date)
        .order_by(Trip.trip_date.asc(), Trip.id.asc())
        .all()
    )

    total_kilometers = sum(trip.kilometers for trip in trips)
    total_reimbursement = sum(trip.reimbursement_amount for trip in trips)

    return MonthlyReportResponse(
        employee_id=employee.id,
        employee_name=employee.full_name,
        year=year,
        month=month,
        total_trips=len(trips),
        total_kilometers=round(total_kilometers, 2),
        total_reimbursement=round(total_reimbursement, 2),
        trips=[MonthlyReportTrip.model_validate(trip) for trip in trips],
    )


@router.get("/monthly/export")
def export_monthly_report(
    employee_id: int = Query(..., gt=0),
    year: int = Query(..., ge=2000, le=2100),
    month: int = Query(..., ge=1, le=12),
    db: Session = Depends(get_db),
):
    employee = db.query(Employee).filter(Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")

    start_date = date(year, month, 1)
    end_date = date(year, month, monthrange(year, month)[1])

    trips = (
        db.query(Trip)
        .filter(Trip.employee_id == employee_id)
        .filter(Trip.trip_date >= start_date)
        .filter(Trip.trip_date <= end_date)
        .order_by(Trip.trip_date.asc(), Trip.id.asc())
        .all()
    )

    vehicle_ids = [trip.vehicle_id for trip in trips if trip.vehicle_id is not None]
    vehicles = {}
    if vehicle_ids:
        vehicle_rows = db.query(Vehicle).filter(Vehicle.id.in_(vehicle_ids)).all()
        vehicles = {vehicle.id: vehicle for vehicle in vehicle_rows}

    total_kilometers = round(sum(trip.kilometers for trip in trips), 2)
    total_reimbursement = round(sum(trip.reimbursement_amount for trip in trips), 2)

    # Use the first trip's rate if trips exist, otherwise default
    report_rate = trips[0].reimbursement_rate if trips else DEFAULT_REIMBURSEMENT_RATE

    report_data = {
        "employee_id": employee.id,
        "employee_name": employee.full_name,
        "employee_address": employee.address,
        "employee_city": employee.city,
        "employee_role": "",
        "year": year,
        "month": month,
        "rate": report_rate,
        "total_trips": len(trips),
        "total_kilometers": total_kilometers,
        "total_reimbursement": total_reimbursement,
        "trips": [
            {
                "id": trip.id,
                "trip_date": trip.trip_date,
                "departure_time": trip.departure_time,
                "purpose": trip.purpose,
                "origin": trip.origin,
                "destination": trip.destination,
                "route_text": trip.route_text,
                "is_round_trip": trip.is_round_trip,
                "kilometers": trip.kilometers,
                "estimated_duration_minutes": trip.estimated_duration_minutes,
                "reimbursement_rate": trip.reimbursement_rate,
                "reimbursement_amount": trip.reimbursement_amount,
                "vehicle_id": trip.vehicle_id,
                "vehicle_label": (
                    f"{vehicles[trip.vehicle_id].make_model}"
                    + (
                        f" ({vehicles[trip.vehicle_id].registration})"
                        if vehicles.get(trip.vehicle_id) and vehicles[trip.vehicle_id].registration
                        else ""
                    )
                    if trip.vehicle_id in vehicles
                    else ""
                ),
            }
            for trip in trips
        ],
    }


    excel_file: BytesIO = build_monthly_report_workbook(report_data)
    filename = f"mesecni_obracun_{employee.id}_{year}_{month:02d}.xlsx"

    return StreamingResponse(
        excel_file,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
    
@router.get("/yearly/export")
def export_yearly_report(
    employee_id: int = Query(..., gt=0),
    year: int = Query(..., ge=2000, le=2100),
    db: Session = Depends(get_db),
):
    employee = db.query(Employee).filter(Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")

    all_trips = (
        db.query(Trip)
        .filter(Trip.employee_id == employee_id)
        .filter(Trip.trip_date >= date(year, 1, 1))
        .filter(Trip.trip_date <= date(year, 12, 31))
        .order_by(Trip.trip_date.asc(), Trip.id.asc())
        .all()
    )

    vehicle_ids = [trip.vehicle_id for trip in all_trips if trip.vehicle_id is not None]
    vehicles = {}
    if vehicle_ids:
        vehicle_rows = db.query(Vehicle).filter(Vehicle.id.in_(vehicle_ids)).all()
        vehicles = {vehicle.id: vehicle for vehicle in vehicle_rows}

    months_payload = {}

    for month in range(1, 13):
        month_trips = [trip for trip in all_trips if trip.trip_date.month == month]
        month_rate = month_trips[0].reimbursement_rate if month_trips else 0.43

        months_payload[month] = {
            "rate": month_rate,
            "trips": [
                {
                    "id": trip.id,
                    "trip_date": trip.trip_date,
                    "departure_time": trip.departure_time,
                    "purpose": trip.purpose,
                    "origin": trip.origin,
                    "destination": trip.destination,
                    "route_text": trip.route_text,
                    "is_round_trip": trip.is_round_trip,
                    "kilometers": trip.kilometers,
                    "estimated_duration_minutes": trip.estimated_duration_minutes,
                    "reimbursement_rate": trip.reimbursement_rate,
                    "reimbursement_amount": trip.reimbursement_amount,
                    "vehicle_id": trip.vehicle_id,
                    "vehicle_label": (
                        f"{vehicles[trip.vehicle_id].make_model}"
                        + (
                            f" ({vehicles[trip.vehicle_id].registration})"
                            if vehicles.get(trip.vehicle_id) and vehicles[trip.vehicle_id].registration
                            else ""
                        )
                        if trip.vehicle_id in vehicles
                        else ""
                    ),
                }
                for trip in month_trips
            ],
        }

    yearly_data = {
        "employee_id": employee.id,
        "employee_name": employee.full_name,
        "employee_address": employee.address,
        "employee_city": employee.city,
        "employee_role": "",
        "year": year,
        "months": months_payload,
    }

    excel_file: BytesIO = build_yearly_report_workbook(yearly_data)
    filename = f"letni_obracun_{employee.id}_{year}.xlsx"

    return StreamingResponse(
        excel_file,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename=\"{filename}\"'},
    )