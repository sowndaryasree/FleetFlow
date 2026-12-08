from sqlalchemy import Column, Integer, String, Date, Float, Time
from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    password = Column(String)


class Vehicle(Base):
    __tablename__ = "vehicles"

    id = Column(Integer, primary_key=True, index=True)
    vehicle_name = Column(String)
    vehicle_number = Column(String)
    vehicle_type = Column(String)
    unit_capacity = Column(String)
    insurance_expiry = Column(Date, nullable=True)
    rc_expiry = Column(Date, nullable=True)


class Driver(Base):
    __tablename__ = "drivers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    phone = Column(String)
    license_number = Column(String, nullable=True)
    license_expiry = Column(Date, nullable=True)
    joining_date = Column(Date, nullable=True)


class Trip(Base):
    __tablename__ = "trips"

    id = Column(Integer, primary_key=True, index=True)
    vehicle = Column(String)
    driver = Column(String)
    material_type = Column(String, nullable=True)
    units = Column(Float, default=0.0)
    loading_location = Column(String, nullable=True)
    delivery_location = Column(String, nullable=True)
    work_type = Column(String, nullable=True)
    work_location = Column(String, nullable=True)
    customer = Column(String)
    loading_cost = Column(Float, default=0.0)
    customer_payment = Column(Float, default=0.0)
    start_date = Column(Date, nullable=True)
    end_date = Column(Date, nullable=True)
    start_time = Column(Time, nullable=True)
    end_time = Column(Time, nullable=True)


class Fuel(Base):
    __tablename__ = "fuel"

    id = Column(Integer, primary_key=True, index=True)
    vehicle = Column(String)
    fuel_type = Column(String)
    litres = Column(Float)
    rate = Column(Float)
    total_cost = Column(Float)
    station = Column(String, nullable=True)
    fuel_date = Column(Date, nullable=True)


class Maintenance(Base):
    __tablename__ = "maintenance"

    id = Column(Integer, primary_key=True, index=True)
    vehicle = Column(String)
    maintenance_type = Column(String)
    cost = Column(Float)
    workshop = Column(String, nullable=True)
    maintenance_date = Column(Date, nullable=True)


class Salary(Base):
    __tablename__ = "salary"

    id = Column(Integer, primary_key=True, index=True)
    driver_name = Column(String)
    amount = Column(Float)
    salary_date = Column(Date, nullable=True)
    notes = Column(String, nullable=True)


class Attendance(Base):
    __tablename__ = "attendance"

    id = Column(Integer, primary_key=True, index=True)
    driver_name = Column(String)
    date = Column(Date)
    status = Column(String)