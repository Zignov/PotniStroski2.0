from datetime import date
from calendar import monthrange

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.trip import Trip
from app.models.employee import Employee
from app.models.vehicle import Vehicle
from app.schemas.trip import TripCreate, TripUpdate, TripResponse
from app.models.location import Location

router = APIRouter(prefix="/trips", tags=["Trips"])



def save_location_if_missing(db: Session, location_name: str):
    normalized = location_name.strip().title()
    if not normalized:
        return

    existing = db.query(Location).filter(Location.name == normalized).first()
    if not existing:
        db.add(Location(name=normalized))


@router.post("/", response_model=TripResponse)
def create_trip(payload: TripCreate, db: Session = Depends(get_db)):
    employee = db.query(Employee).filter(Employee.id == payload.employee_id).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")

    if payload.vehicle_id is not None:
        vehicle = db.query(Vehicle).filter(Vehicle.id == payload.vehicle_id).first()
        if not vehicle:
            raise HTTPException(status_code=404, detail="Vehicle not found")
        

    reimbursement_amount = round(payload.kilometers * payload.reimbursement_rate, 2)

    trip = Trip(
        trip_date=payload.trip_date,
        departure_time=payload.departure_time,
        purpose=payload.purpose,
        origin=payload.origin,
        destination=payload.destination,
        route_text=payload.route_text,
        is_round_trip=payload.is_round_trip,
        kilometers=payload.kilometers,
        estimated_duration_minutes=payload.estimated_duration_minutes,
        reimbursement_rate=payload.reimbursement_rate,
        reimbursement_amount=reimbursement_amount,
        employee_id=payload.employee_id,
        vehicle_id=payload.vehicle_id,
    )

    save_location_if_missing(db, payload.origin)
    save_location_if_missing(db, payload.destination)
    db.add(trip)
    db.commit()
    db.refresh(trip)
    return trip


@router.get("/", response_model=list[TripResponse])
def list_trips(
    employee_id: int | None = Query(default=None, gt=0),
    year: int | None = Query(default=None, ge=2000, le=2100),
    month: int | None = Query(default=None, ge=1, le=12),
    db: Session = Depends(get_db),
):
    query = db.query(Trip)

    if employee_id is not None:
        query = query.filter(Trip.employee_id == employee_id)

    if year is not None and month is not None:
        start_date = date(year, month, 1)
        end_date = date(year, month, monthrange(year, month)[1])
        query = query.filter(Trip.trip_date >= start_date).filter(Trip.trip_date <= end_date)
    elif year is not None or month is not None:
        raise HTTPException(
            status_code=400,
            detail="Za filtriranje po datumu sta potrebna oba parametra: year in month",
        )

    return query.order_by(Trip.trip_date.desc(), Trip.id.desc()).all()


@router.put("/{trip_id}", response_model=TripResponse)
def update_trip(trip_id: int, payload: TripUpdate, db: Session = Depends(get_db)):
    trip = db.query(Trip).filter(Trip.id == trip_id).first()
    if not trip:
        raise HTTPException(status_code=404, detail="Pot ni bila najdena")

    employee = db.query(Employee).filter(Employee.id == payload.employee_id).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")

    if payload.vehicle_id is not None:
        vehicle = db.query(Vehicle).filter(Vehicle.id == payload.vehicle_id).first()
        if not vehicle:
            raise HTTPException(status_code=404, detail="Vehicle not found")


    trip.trip_date = payload.trip_date
    trip.departure_time = payload.departure_time
    trip.purpose = payload.purpose
    trip.origin = payload.origin
    trip.destination = payload.destination
    trip.route_text = payload.route_text
    trip.is_round_trip = payload.is_round_trip
    trip.kilometers = payload.kilometers
    trip.estimated_duration_minutes = payload.estimated_duration_minutes
    trip.reimbursement_rate = payload.reimbursement_rate
    trip.reimbursement_amount = round(payload.kilometers * payload.reimbursement_rate, 2)
    trip.employee_id = payload.employee_id
    trip.vehicle_id = payload.vehicle_id

    save_location_if_missing(db, payload.origin)
    save_location_if_missing(db, payload.destination)
    db.commit()
    db.refresh(trip)
    return trip


@router.delete("/{trip_id}")
def delete_trip(trip_id: int, db: Session = Depends(get_db)):
    trip = db.query(Trip).filter(Trip.id == trip_id).first()
    if not trip:
        raise HTTPException(status_code=404, detail="Pot ni bila najdena")

    db.delete(trip)
    db.commit()

    return {"message": f"Pot z ID {trip_id} je bila izbrisana"}