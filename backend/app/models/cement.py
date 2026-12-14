from __future__ import annotations

from datetime import date

from sqlalchemy import Date, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin


class Plant(Base, TimestampMixin):
    __tablename__ = "plants"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False, unique=True)
    location: Mapped[str] = mapped_column(String(180), nullable=False)
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    available_stock_mt: Mapped[float] = mapped_column(Float, default=0)
    production_capacity_mt: Mapped[float] = mapped_column(Float, default=0)
    dispatch_capacity_mt: Mapped[float] = mapped_column(Float, default=0)
    cement_grades: Mapped[str] = mapped_column(String(180), default="")


class Warehouse(Base, TimestampMixin):
    __tablename__ = "warehouses"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False, unique=True)
    location: Mapped[str] = mapped_column(String(180), nullable=False)
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    storage_capacity_mt: Mapped[float] = mapped_column(Float, default=0)
    current_inventory_mt: Mapped[float] = mapped_column(Float, default=0)
    demand_mt: Mapped[float] = mapped_column(Float, default=0)
    reorder_threshold_mt: Mapped[float] = mapped_column(Float, default=0)


class CementProduct(Base, TimestampMixin):
    __tablename__ = "cement_products"
    id: Mapped[int] = mapped_column(primary_key=True)
    grade: Mapped[str] = mapped_column(String(40), nullable=False, unique=True)
    description: Mapped[str] = mapped_column(String(255), default="")


class Inventory(Base, TimestampMixin):
    __tablename__ = "inventory"
    id: Mapped[int] = mapped_column(primary_key=True)
    site_type: Mapped[str] = mapped_column(String(20), nullable=False)
    site_id: Mapped[int] = mapped_column(Integer, nullable=False)
    cement_grade: Mapped[str] = mapped_column(String(40), nullable=False)
    available_stock_mt: Mapped[float] = mapped_column(Float, default=0)
    reserved_stock_mt: Mapped[float] = mapped_column(Float, default=0)
    dispatched_stock_mt: Mapped[float] = mapped_column(Float, default=0)
    incoming_stock_mt: Mapped[float] = mapped_column(Float, default=0)
    storage_capacity_mt: Mapped[float] = mapped_column(Float, default=0)


class DispatchOrder(Base, TimestampMixin):
    __tablename__ = "dispatch_orders"
    id: Mapped[int] = mapped_column(primary_key=True)
    dispatch_number: Mapped[str] = mapped_column(String(32), unique=True, nullable=False)
    plant_id: Mapped[int] = mapped_column(ForeignKey("plants.id"), nullable=False)
    warehouse_id: Mapped[int] = mapped_column(ForeignKey("warehouses.id"), nullable=False)
    cement_grade: Mapped[str] = mapped_column(String(40), nullable=False)
    quantity_mt: Mapped[float] = mapped_column(Float, nullable=False)
    transportation_mode: Mapped[str] = mapped_column(String(20), default="ROAD")
    priority: Mapped[str] = mapped_column(String(20), default="NORMAL")
    planned_dispatch_date: Mapped[date] = mapped_column(Date, nullable=False)
    expected_delivery_date: Mapped[date] = mapped_column(Date, nullable=False)
    actual_delivery_date: Mapped[date | None] = mapped_column(Date)
    status: Mapped[str] = mapped_column(String(20), default="PENDING")
    notes: Mapped[str | None] = mapped_column(Text)


class FreightRate(Base, TimestampMixin):
    __tablename__ = "freight_rates"
    id: Mapped[int] = mapped_column(primary_key=True)
    transportation_mode: Mapped[str] = mapped_column(String(20), nullable=False)
    rate_per_mt_km: Mapped[float] = mapped_column(Float, nullable=False)
    fixed_loading_charge: Mapped[float] = mapped_column(Float, default=0)
    fixed_unloading_charge: Mapped[float] = mapped_column(Float, default=0)


class EmissionFactor(Base, TimestampMixin):
    __tablename__ = "emission_factors"
    id: Mapped[int] = mapped_column(primary_key=True)
    transportation_mode: Mapped[str] = mapped_column(String(20), nullable=False, unique=True)
    kg_co2_per_tonne_km: Mapped[float] = mapped_column(Float, nullable=False)
