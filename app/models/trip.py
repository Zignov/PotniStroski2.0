from sqlalchemy import Column, Integer, String, Float, Date, Time, Boolean, ForeignKey
from sqlalchemy.orm import relationship

from app.db.database import Base


class Trip(Base):
    __tablename__ = "trips"

    id = Column(Integer, primary_key=True, index=True)

    trip_date = Column(Date, nullable=False)
    departure_time = Column(Time, nullable=False)

    purpose = Column(String, nullable=False)

    origin = Column(String, nullable=False)
    destination = Column(String, nullable=False)
    route_text = Column(String, nullable=True)

    is_round_trip = Column(Boolean, nullable=False, default=False)

    kilometers = Column(Float, nullable=False)
    estimated_duration_minutes = Column(Integer, nullable=False, default=0)

    reimbursement_rate = Column(Float, nullable=False, default=0.43)
    reimbursement_amount = Column(Float, nullable=False)

    employee_id = Column(Integer, ForeignKey("employees.id"), nullable=False)
    vehicle_id = Column(Integer, ForeignKey("vehicles.id"), nullable=True)

    employee = relationship("Employee", back_populates="trips")
    vehicle = relationship("Vehicle", back_populates="trips")