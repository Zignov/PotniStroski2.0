from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from app.db.database import Base


class Vehicle(Base):
    __tablename__ = "vehicles"

    id = Column(Integer, primary_key=True, index=True)
    make_model = Column(String, nullable=False)
    registration = Column(String, nullable=True)

    trips = relationship("Trip", back_populates="vehicle")