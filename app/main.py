from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.paths import resource_path
from app.db.database import Base, engine
from app.api.routes_employees import router as employees_router
from app.api.routes_vehicles import router as vehicles_router
from app.api.routes_trips import router as trips_router
from app.api.routes_reports import router as reports_router
from app.api.routes_distance import router as distance_router
from app.api.routes_locations import router as locations_router

from app.models.employee import Employee  # noqa: F401
from app.models.vehicle import Vehicle  # noqa: F401
from app.models.trip import Trip  # noqa: F401
from app.models.location import Location  # noqa: F401

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Potni stroški API")

app.mount("/static", StaticFiles(directory=str(resource_path("app/static"))), name="static")
templates = Jinja2Templates(directory=str(resource_path("app/templates")))

app.include_router(employees_router)
app.include_router(vehicles_router)
app.include_router(trips_router)
app.include_router(reports_router)
app.include_router(distance_router)
app.include_router(locations_router)


@app.get("/")
def root():
    return {"message": "Potni stroški API deluje"}


@app.get("/app")
def web_app(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})