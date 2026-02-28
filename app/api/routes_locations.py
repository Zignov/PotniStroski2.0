from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.location import Location

router = APIRouter(prefix="/locations", tags=["Locations"])


@router.get("/")
def search_locations(
    q: str = Query(default="", min_length=0),
    limit: int = Query(default=10, ge=1, le=20),
    db: Session = Depends(get_db),
):
    query = db.query(Location)

    if q.strip():
        query = query.filter(Location.name.ilike(f"{q.strip()}%"))

    locations = query.order_by(Location.name.asc()).limit(limit).all()
    return [{"id": location.id, "name": location.name} for location in locations]