from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.employee import Employee
from app.models.trip import Trip
from app.schemas.employee import EmployeeCreate, EmployeeResponse

router = APIRouter(prefix="/employees", tags=["Employees"])


@router.post("/", response_model=EmployeeResponse)
def create_employee(payload: EmployeeCreate, db: Session = Depends(get_db)):
    employee = Employee(
        full_name=payload.full_name,
        address=payload.address,
        city=payload.city,
    )
    db.add(employee)
    db.commit()
    db.refresh(employee)
    return employee


@router.get("/", response_model=list[EmployeeResponse])
def list_employees(db: Session = Depends(get_db)):
    return db.query(Employee).order_by(Employee.full_name.asc()).all()


@router.delete("/{employee_id}")
def delete_employee(employee_id: int, db: Session = Depends(get_db)):
    employee = db.query(Employee).filter(Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Zaposleni ni bil najden")

    has_trips = db.query(Trip).filter(Trip.employee_id == employee_id).first()
    if has_trips:
        raise HTTPException(
            status_code=400,
            detail="Zaposlenega ni mogoče izbrisati, ker ima shranjene poti",
        )

    db.delete(employee)
    db.commit()

    return {"message": f"Zaposleni z ID {employee_id} je bil izbrisan"}