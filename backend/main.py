import io
import os
from collections import defaultdict
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from openpyxl import Workbook
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.orm import Session

import models
from database import engine, get_db

app = FastAPI(title="FleetFlow API")
router = APIRouter(prefix="/api")

models.Base.metadata.create_all(bind=engine)

# Ensure new columns exist on existing Supabase tables without manual SQL
with engine.begin() as conn:
    conn.execute(text("ALTER TABLE trips ADD COLUMN IF NOT EXISTS work_type VARCHAR"))
    conn.execute(text("ALTER TABLE trips ADD COLUMN IF NOT EXISTS work_location VARCHAR"))

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def parse_date(val: Optional[str]):
    if not val or not val.strip():
        return None
    return datetime.strptime(val.strip()[:10], "%Y-%m-%d").date()


def parse_time(val: Optional[str]):
    if not val or not val.strip():
        return None
    return datetime.strptime(val.strip()[:5], "%H:%M").time()


# ---------------- AUTH ----------------

class LoginRequest(BaseModel):
    username: str
    password: str


@router.post("/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.username == payload.username.strip()).first()
    if user and user.password == payload.password:
        return {"ok": True, "username": user.username}

    admin_user = os.getenv("ADMIN_USERNAME", "harish")
    admin_pass = os.getenv("ADMIN_PASSWORD", "12345")
    if payload.username.strip() == admin_user and payload.password == admin_pass:
        return {"ok": True, "username": admin_user}

    raise HTTPException(status_code=401, detail="Invalid username or password")


# ---------------- VEHICLES ----------------

@router.get("/get_vehicles")
def get_vehicles(db: Session = Depends(get_db)):
    return db.query(models.Vehicle).order_by(models.Vehicle.id.desc()).all()


@router.post("/add_vehicle")
def add_vehicle(
    vehicle_name: str,
    vehicle_number: str,
    vehicle_type: str,
    unit_capacity: str = "",
    db: Session = Depends(get_db),
):
    clean_num = vehicle_number.strip().upper()
    if not vehicle_name.strip() or not clean_num:
        raise HTTPException(status_code=400, detail="Vehicle name and number are required")

    dup = db.query(models.Vehicle).filter(models.Vehicle.vehicle_number == clean_num).first()
    if dup:
        raise HTTPException(status_code=400, detail="Vehicle number already exists")

    vehicle = models.Vehicle(
        vehicle_name=vehicle_name.strip(),
        vehicle_number=clean_num,
        vehicle_type=vehicle_type.strip(),
        unit_capacity="" if vehicle_type.strip().upper() == "JCB" else unit_capacity.strip(),
    )
    db.add(vehicle)
    db.commit()
    return {"message": "Vehicle added"}


@router.put("/update_vehicle/{id}")
def update_vehicle(
    id: int,
    vehicle_name: str,
    vehicle_number: str,
    vehicle_type: str,
    unit_capacity: str = "",
    db: Session = Depends(get_db),
):
    vehicle = db.query(models.Vehicle).filter(models.Vehicle.id == id).first()
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")

    vehicle.vehicle_name = vehicle_name.strip()
    vehicle.vehicle_number = vehicle_number.strip().upper()
    vehicle.vehicle_type = vehicle_type.strip()
    vehicle.unit_capacity = "" if vehicle_type.strip().upper() == "JCB" else unit_capacity.strip()
    db.commit()
    return {"message": "Vehicle updated"}


@router.delete("/delete_vehicle/{id}")
def delete_vehicle(id: int, db: Session = Depends(get_db)):
    vehicle = db.query(models.Vehicle).filter(models.Vehicle.id == id).first()
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    db.delete(vehicle)
    db.commit()
    return {"message": "Vehicle deleted"}


# ---------------- DRIVERS ----------------

@router.get("/get_drivers")
def get_drivers(db: Session = Depends(get_db)):
    return db.query(models.Driver).order_by(models.Driver.id.desc()).all()


@router.post("/add_driver")
def add_driver(name: str, phone: str, license_number: str = "", db: Session = Depends(get_db)):
    if not name.strip() or not phone.strip():
        raise HTTPException(status_code=400, detail="Driver name and phone are required")

    driver = models.Driver(
        name=name.strip(),
        phone=phone.strip(),
        license_number=license_number.strip(),
    )
    db.add(driver)
    db.commit()
    return {"message": "Driver added"}


@router.put("/update_driver/{id}")
def update_driver(id: int, name: str, phone: str, license_number: str = "", db: Session = Depends(get_db)):
    driver = db.query(models.Driver).filter(models.Driver.id == id).first()
    if not driver:
        raise HTTPException(status_code=404, detail="Driver not found")

    driver.name = name.strip()
    driver.phone = phone.strip()
    driver.license_number = license_number.strip()
    db.commit()
    return {"message": "Driver updated"}


@router.delete("/delete_driver/{id}")
def delete_driver(id: int, db: Session = Depends(get_db)):
    driver = db.query(models.Driver).filter(models.Driver.id == id).first()
    if not driver:
        raise HTTPException(status_code=404, detail="Driver not found")
    db.delete(driver)
    db.commit()
    return {"message": "Driver deleted"}


# ---------------- TRIPS ----------------

@router.get("/get_trips")
def get_trips(db: Session = Depends(get_db)):
    return db.query(models.Trip).order_by(models.Trip.id.desc()).all()


@router.post("/add_trip")
def add_trip(
    vehicle: str,
    driver: str,
    customer: str,
    material_type: str = "",
    units: float = 0.0,
    loading_location: str = "",
    delivery_location: str = "",
    work_type: str = "",
    work_location: str = "",
    loading_cost: float = 0.0,
    customer_payment: float = 0.0,
    start_date: str = "",
    end_date: str = "",
    start_time: str = "",
    end_time: str = "",
    db: Session = Depends(get_db),
):
    s_date = parse_date(start_date)
    e_date = parse_date(end_date)
    if s_date and e_date and e_date < s_date:
        raise HTTPException(status_code=400, detail="End date cannot be earlier than start date")

    trip = models.Trip(
        vehicle=vehicle.strip(),
        driver=driver.strip(),
        material_type=material_type.strip(),
        units=max(0.0, float(units or 0)),
        loading_location=loading_location.strip(),
        delivery_location=delivery_location.strip(),
        work_type=work_type.strip(),
        work_location=work_location.strip(),
        customer=customer.strip(),
        loading_cost=max(0.0, float(loading_cost or 0)),
        customer_payment=max(0.0, float(customer_payment or 0)),
        start_date=s_date,
        end_date=e_date,
        start_time=parse_time(start_time),
        end_time=parse_time(end_time),
    )
    db.add(trip)
    db.commit()
    return {"message": "Trip added"}


@router.put("/update_trip/{id}")
def update_trip(
    id: int,
    vehicle: str,
    driver: str,
    customer: str,
    material_type: str = "",
    units: float = 0.0,
    loading_location: str = "",
    delivery_location: str = "",
    work_type: str = "",
    work_location: str = "",
    loading_cost: float = 0.0,
    customer_payment: float = 0.0,
    start_date: str = "",
    end_date: str = "",
    start_time: str = "",
    end_time: str = "",
    db: Session = Depends(get_db),
):
    trip = db.query(models.Trip).filter(models.Trip.id == id).first()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")

    s_date = parse_date(start_date)
    e_date = parse_date(end_date)
    if s_date and e_date and e_date < s_date:
        raise HTTPException(status_code=400, detail="End date cannot be earlier than start date")

    trip.vehicle = vehicle.strip()
    trip.driver = driver.strip()
    trip.material_type = material_type.strip()
    trip.units = max(0.0, float(units or 0))
    trip.loading_location = loading_location.strip()
    trip.delivery_location = delivery_location.strip()
    trip.work_type = work_type.strip()
    trip.work_location = work_location.strip()
    trip.customer = customer.strip()
    trip.loading_cost = max(0.0, float(loading_cost or 0))
    trip.customer_payment = max(0.0, float(customer_payment or 0))
    trip.start_date = s_date
    trip.end_date = e_date
    trip.start_time = parse_time(start_time)
    trip.end_time = parse_time(end_time)
    db.commit()
    return {"message": "Trip updated"}


@router.delete("/delete_trip/{id}")
def delete_trip(id: int, db: Session = Depends(get_db)):
    trip = db.query(models.Trip).filter(models.Trip.id == id).first()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    db.delete(trip)
    db.commit()
    return {"message": "Trip deleted"}


# ---------------- FUEL ----------------

@router.get("/get_fuel")
def get_fuel(db: Session = Depends(get_db)):
    return db.query(models.Fuel).order_by(models.Fuel.id.desc()).all()


@router.post("/add_fuel")
def add_fuel(
    vehicle: str,
    fuel_type: str,
    litres: float,
    rate: float,
    station: str = "",
    fuel_date: str = "",
    db: Session = Depends(get_db),
):
    if litres <= 0 or rate <= 0:
        raise HTTPException(status_code=400, detail="Litres and rate must be greater than 0")

    fuel = models.Fuel(
        vehicle=vehicle.strip(),
        fuel_type=fuel_type.strip(),
        litres=litres,
        rate=rate,
        total_cost=round(litres * rate, 2),
        station=station.strip(),
        fuel_date=parse_date(fuel_date),
    )
    db.add(fuel)
    db.commit()
    return {"message": "Fuel added"}


@router.put("/update_fuel/{id}")
def update_fuel(
    id: int,
    vehicle: str,
    fuel_type: str,
    litres: float,
    rate: float,
    station: str = "",
    fuel_date: str = "",
    db: Session = Depends(get_db),
):
    fuel = db.query(models.Fuel).filter(models.Fuel.id == id).first()
    if not fuel:
        raise HTTPException(status_code=404, detail="Fuel record not found")

    fuel.vehicle = vehicle.strip()
    fuel.fuel_type = fuel_type.strip()
    fuel.litres = litres
    fuel.rate = rate
    fuel.total_cost = round(litres * rate, 2)
    fuel.station = station.strip()
    fuel.fuel_date = parse_date(fuel_date)
    db.commit()
    return {"message": "Fuel updated"}


@router.delete("/delete_fuel/{id}")
def delete_fuel(id: int, db: Session = Depends(get_db)):
    fuel = db.query(models.Fuel).filter(models.Fuel.id == id).first()
    if not fuel:
        raise HTTPException(status_code=404, detail="Fuel record not found")
    db.delete(fuel)
    db.commit()
    return {"message": "Fuel deleted"}


# ---------------- MAINTENANCE ----------------

@router.get("/get_maintenance")
def get_maintenance(db: Session = Depends(get_db)):
    return db.query(models.Maintenance).order_by(models.Maintenance.id.desc()).all()


@router.post("/add_maintenance")
def add_maintenance(
    vehicle: str,
    maintenance_type: str,
    cost: float,
    workshop: str = "",
    maintenance_date: str = "",
    db: Session = Depends(get_db),
):
    if cost < 0:
        raise HTTPException(status_code=400, detail="Cost cannot be negative")

    record = models.Maintenance(
        vehicle=vehicle.strip(),
        maintenance_type=maintenance_type.strip(),
        cost=cost,
        workshop=workshop.strip(),
        maintenance_date=parse_date(maintenance_date),
    )
    db.add(record)
    db.commit()
    return {"message": "Maintenance added"}


@router.put("/update_maintenance/{id}")
def update_maintenance(
    id: int,
    vehicle: str,
    maintenance_type: str,
    cost: float,
    workshop: str = "",
    maintenance_date: str = "",
    db: Session = Depends(get_db),
):
    record = db.query(models.Maintenance).filter(models.Maintenance.id == id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Maintenance record not found")

    record.vehicle = vehicle.strip()
    record.maintenance_type = maintenance_type.strip()
    record.cost = cost
    record.workshop = workshop.strip()
    record.maintenance_date = parse_date(maintenance_date)
    db.commit()
    return {"message": "Maintenance updated"}


@router.delete("/delete_maintenance/{id}")
def delete_maintenance(id: int, db: Session = Depends(get_db)):
    record = db.query(models.Maintenance).filter(models.Maintenance.id == id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Maintenance record not found")
    db.delete(record)
    db.commit()
    return {"message": "Maintenance deleted"}


# ---------------- SALARY ----------------

@router.get("/get_salary")
def get_salary(db: Session = Depends(get_db)):
    return db.query(models.Salary).order_by(models.Salary.id.desc()).all()


@router.post("/add_salary")
def add_salary(
    driver_name: str,
    amount: float,
    notes: str = "",
    salary_date: str = "",
    db: Session = Depends(get_db),
):
    if amount <= 0:
        raise HTTPException(status_code=400, detail="Salary amount must be greater than 0")

    salary = models.Salary(
        driver_name=driver_name.strip(),
        amount=amount,
        notes=notes.strip(),
        salary_date=parse_date(salary_date),
    )
    db.add(salary)
    db.commit()
    return {"message": "Salary added"}


@router.put("/update_salary/{id}")
def update_salary(
    id: int,
    driver_name: str,
    amount: float,
    notes: str = "",
    salary_date: str = "",
    db: Session = Depends(get_db),
):
    salary = db.query(models.Salary).filter(models.Salary.id == id).first()
    if not salary:
        raise HTTPException(status_code=404, detail="Salary record not found")

    salary.driver_name = driver_name.strip()
    salary.amount = amount
    salary.notes = notes.strip()
    salary.salary_date = parse_date(salary_date)
    db.commit()
    return {"message": "Salary updated"}


@router.delete("/delete_salary/{id}")
def delete_salary(id: int, db: Session = Depends(get_db)):
    salary = db.query(models.Salary).filter(models.Salary.id == id).first()
    if not salary:
        raise HTTPException(status_code=404, detail="Salary record not found")
    db.delete(salary)
    db.commit()
    return {"message": "Salary deleted"}


# ---------------- ATTENDANCE ----------------

@router.get("/get_attendance")
def get_attendance(db: Session = Depends(get_db)):
    rows = db.query(models.Attendance).all()
    return [
        {"driver_name": a.driver_name, "date": str(a.date), "status": a.status}
        for a in rows
    ]


@router.post("/add_attendance")
def add_attendance(driver_name: str, date: str, status: str, db: Session = Depends(get_db)):
    date_obj = parse_date(date)
    if not date_obj:
        raise HTTPException(status_code=400, detail="Invalid date format")

    record = (
        db.query(models.Attendance)
        .filter(
            models.Attendance.driver_name == driver_name.strip(),
            models.Attendance.date == date_obj,
        )
        .first()
    )

    if status == "Clear":
        if record:
            db.delete(record)
    elif record:
        record.status = status
    else:
        db.add(
            models.Attendance(
                driver_name=driver_name.strip(),
                date=date_obj,
                status=status,
            )
        )

    db.commit()
    return {"message": "Attendance saved"}


# ---------------- ANALYTICS & REPORTS ----------------

@router.get("/monthly_report")
def monthly_report(db: Session = Depends(get_db)):
    trips = db.query(models.Trip).all()
    monthly = defaultdict(float)
    for t in trips:
        key = t.start_date.strftime("%Y-%m") if t.start_date else "Undated"
        monthly[key] += float(t.customer_payment or 0)
    return dict(sorted(monthly.items()))


@router.get("/vehicle_report")
def vehicle_report(db: Session = Depends(get_db)):
    trips = db.query(models.Trip).all()
    fuel = db.query(models.Fuel).all()
    maint = db.query(models.Maintenance).all()

    net_by_vehicle = defaultdict(float)
    for t in trips:
        net_by_vehicle[t.vehicle] += float(t.customer_payment or 0) - float(t.loading_cost or 0)
    for f in fuel:
        net_by_vehicle[f.vehicle] -= float(f.total_cost or 0)
    for m in maint:
        net_by_vehicle[m.vehicle] -= float(m.cost or 0)

    return {k: round(v, 2) for k, v in net_by_vehicle.items()}


@router.get("/export_full_report")
def export_full_report(db: Session = Depends(get_db)):
    wb = Workbook()
    default_sheet = wb.active
    wb.remove(default_sheet)

    def add_sheet(title: str, headers: list, rows: list):
        ws = wb.create_sheet(title=title)
        ws.append(headers)
        for r in rows:
            ws.append(r)

    trips = db.query(models.Trip).all()
    add_sheet(
        "Trips",
        ["Vehicle", "Driver", "Material / Work", "Units", "Customer", "Loading Cost", "Payment", "Start Date", "End Date"],
        [
            [
                t.vehicle,
                t.driver,
                t.work_type or t.material_type or "-",
                t.units or 0,
                t.customer,
                t.loading_cost or 0,
                t.customer_payment or 0,
                str(t.start_date or ""),
                str(t.end_date or ""),
            ]
            for t in trips
        ],
    )

    fuel = db.query(models.Fuel).all()
    add_sheet(
        "Fuel",
        ["Vehicle", "Fuel Type", "Litres", "Rate", "Total Cost", "Station", "Date"],
        [[f.vehicle, f.fuel_type, f.litres, f.rate, f.total_cost, f.station or "", str(f.fuel_date or "")] for f in fuel],
    )

    maint = db.query(models.Maintenance).all()
    add_sheet(
        "Maintenance",
        ["Vehicle", "Type", "Cost", "Workshop", "Date"],
        [[m.vehicle, m.maintenance_type, m.cost, m.workshop or "", str(m.maintenance_date or "")] for m in maint],
    )

    salary = db.query(models.Salary).all()
    add_sheet(
        "Salary",
        ["Driver", "Amount", "Notes", "Date"],
        [[s.driver_name, s.amount, s.notes or "", str(s.salary_date or "")] for s in salary],
    )

    vehicles = db.query(models.Vehicle).all()
    add_sheet(
        "Vehicles",
        ["Name", "Number", "Type", "Capacity"],
        [[v.vehicle_name, v.vehicle_number, v.vehicle_type, v.unit_capacity or "-"] for v in vehicles],
    )

    drivers = db.query(models.Driver).all()
    add_sheet(
        "Drivers",
        ["Name", "Phone", "License"],
        [[d.name, d.phone, d.license_number or "-"] for d in drivers],
    )

    attendance = db.query(models.Attendance).all()
    add_sheet(
        "Attendance",
        ["Driver", "Date", "Status"],
        [[a.driver_name, str(a.date), a.status] for a in attendance],
    )

    stream = io.BytesIO()
    wb.save(stream)
    stream.seek(0)

    return StreamingResponse(
        stream,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=fleetflow_report.xlsx"},
    )


app.include_router(router)