from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.vehicle import Vehicle
from app.models.trip import Trip
from app.schemas.vehicle import VehicleCreate, VehicleResponse

router = APIRouter(prefix="/vehicles", tags=["Vehicles"])


@router.post("/", response_model=VehicleResponse)
def create_vehicle(payload: VehicleCreate, db: Session = Depends(get_db)):
    vehicle = Vehicle(
        make_model=payload.make_model,
        registration=payload.registration,
    )
    db.add(vehicle)
    db.commit()
    db.refresh(vehicle)
    return vehicle


@router.get("/", response_model=list[VehicleResponse])
def list_vehicles(db: Session = Depends(get_db)):
    return db.query(Vehicle).order_by(Vehicle.make_model.asc()).all()


@router.delete("/{vehicle_id}")
def delete_vehicle(vehicle_id: int, db: Session = Depends(get_db)):
    vehicle = db.query(Vehicle).filter(Vehicle.id == vehicle_id).first()
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vozilo ni bilo najdeno")

    has_trips = db.query(Trip).filter(Trip.vehicle_id == vehicle_id).first()
    if has_trips:
        raise HTTPException(
            status_code=400,
            detail="Vozila ni mogoče izbrisati, ker je uporabljeno v shranjenih poteh",
        )

    db.delete(vehicle)
    db.commit()

    return {"message": f"Vozilo z ID {vehicle_id} je bilo izbrisano"}