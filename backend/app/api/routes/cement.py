from __future__ import annotations

from datetime import date
from math import asin, cos, radians, sin, sqrt

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field, model_validator
from typing import Literal
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies.auth import get_current_user
from app.db.session import get_db
from app.models.cement import (
    DispatchOrder,
    EmissionFactor,
    FreightRate,
    Inventory,
    Plant,
    Warehouse,
)

router = APIRouter(prefix="/cement", tags=["cement"])


class PlantIn(BaseModel):
    name: str
    location: str
    latitude: float
    longitude: float
    available_stock_mt: float = 0
    production_capacity_mt: float = 0
    dispatch_capacity_mt: float = 0
    cement_grades: str = ""


class WarehouseIn(BaseModel):
    name: str
    location: str
    latitude: float
    longitude: float
    storage_capacity_mt: float = 0
    current_inventory_mt: float = 0
    demand_mt: float = 0
    reorder_threshold_mt: float = 0


class InventoryIn(BaseModel):
    site_type: Literal["PLANT", "WAREHOUSE"]
    site_id: int = Field(gt=0)
    cement_grade: str
    available_stock_mt: float = Field(ge=0)
    reserved_stock_mt: float = Field(default=0, ge=0)
    dispatched_stock_mt: float = Field(default=0, ge=0)
    incoming_stock_mt: float = Field(default=0, ge=0)
    storage_capacity_mt: float = Field(default=0, ge=0)


class DispatchIn(BaseModel):
    plant_id: int
    warehouse_id: int
    cement_grade: str
    quantity_mt: float = Field(gt=0)
    transportation_mode: Literal["ROAD", "RAIL", "MULTIMODAL"] = "ROAD"
    priority: Literal["LOW", "NORMAL", "HIGH", "URGENT"] = "NORMAL"
    planned_dispatch_date: date
    expected_delivery_date: date
    actual_delivery_date: date | None = None
    status: Literal["PENDING", "PLANNED", "IN TRANSIT", "DELIVERED", "DELAYED", "CANCELLED"] = "PENDING"
    notes: str | None = None

    @model_validator(mode="after")
    def delivery_date_must_follow_dispatch(self):
        if self.expected_delivery_date < self.planned_dispatch_date:
            raise ValueError("Expected delivery date cannot be before planned dispatch date")
        return self


@router.get("/plants")
async def plants(db: AsyncSession = Depends(get_db), _=Depends(get_current_user)):
    return (await db.execute(select(Plant).order_by(Plant.name))).scalars().all()


@router.post("/plants", status_code=201)
async def create_plant(data: PlantIn, db: AsyncSession = Depends(get_db), _=Depends(get_current_user)):
    plant = Plant(**data.model_dump())
    db.add(plant)
    await db.commit()
    await db.refresh(plant)
    return plant


@router.patch("/plants/{plant_id}")
async def update_plant(plant_id: int, data: PlantIn, db: AsyncSession = Depends(get_db), _=Depends(get_current_user)):
    plant = await db.get(Plant, plant_id)
    if not plant:
        raise HTTPException(404, "Plant not found")
    for key, value in data.model_dump().items():
        setattr(plant, key, value)
    await db.commit()
    await db.refresh(plant)
    return plant


@router.delete("/plants/{plant_id}")
async def delete_plant(plant_id: int, db: AsyncSession = Depends(get_db), _=Depends(get_current_user)):
    plant = await db.get(Plant, plant_id)
    if not plant:
        raise HTTPException(404, "Plant not found")
    linked = await db.execute(select(func.count(DispatchOrder.id)).where(DispatchOrder.plant_id == plant_id))
    if linked.scalar_one():
        raise HTTPException(409, "Plant cannot be deleted while dispatch orders reference it")
    await db.delete(plant)
    await db.commit()
    return {"message": "Plant deleted"}


@router.get("/warehouses")
async def warehouses(db: AsyncSession = Depends(get_db), _=Depends(get_current_user)):
    return (await db.execute(select(Warehouse).order_by(Warehouse.name))).scalars().all()


@router.post("/warehouses", status_code=201)
async def create_warehouse(data: WarehouseIn, db: AsyncSession = Depends(get_db), _=Depends(get_current_user)):
    warehouse = Warehouse(**data.model_dump())
    db.add(warehouse)
    await db.commit()
    await db.refresh(warehouse)
    return warehouse


@router.patch("/warehouses/{warehouse_id}")
async def update_warehouse(warehouse_id: int, data: WarehouseIn, db: AsyncSession = Depends(get_db), _=Depends(get_current_user)):
    warehouse = await db.get(Warehouse, warehouse_id)
    if not warehouse:
        raise HTTPException(404, "Warehouse not found")
    for key, value in data.model_dump().items():
        setattr(warehouse, key, value)
    await db.commit()
    await db.refresh(warehouse)
    return warehouse


@router.delete("/warehouses/{warehouse_id}")
async def delete_warehouse(warehouse_id: int, db: AsyncSession = Depends(get_db), _=Depends(get_current_user)):
    warehouse = await db.get(Warehouse, warehouse_id)
    if not warehouse:
        raise HTTPException(404, "Warehouse not found")
    linked = await db.execute(select(func.count(DispatchOrder.id)).where(DispatchOrder.warehouse_id == warehouse_id))
    if linked.scalar_one():
        raise HTTPException(409, "Warehouse cannot be deleted while dispatch orders reference it")
    await db.delete(warehouse)
    await db.commit()
    return {"message": "Warehouse deleted"}


@router.get("/dispatches")
async def dispatches(
    page: int = Query(1, ge=1),
    page_size: int = Query(25, ge=1, le=200),
    status: str | None = None,
    search: str | None = None,
    db: AsyncSession = Depends(get_db),
    _=Depends(get_current_user),
):
    stmt = select(DispatchOrder)
    if status:
        stmt = stmt.where(DispatchOrder.status == status.upper())
    if search:
        stmt = stmt.where(DispatchOrder.dispatch_number.ilike(f"%{search}%"))
    count = int((await db.execute(select(func.count()).select_from(stmt.subquery()))).scalar_one())
    rows = (await db.execute(stmt.order_by(DispatchOrder.id.desc()).offset((page - 1) * page_size).limit(page_size))).scalars().all()
    return {"items": rows, "total": count, "page": page, "page_size": page_size, "pages": (count + page_size - 1) // page_size}


@router.post("/dispatches", status_code=201)
async def create_dispatch(data: DispatchIn, db: AsyncSession = Depends(get_db), _=Depends(get_current_user)):
    plant = await db.get(Plant, data.plant_id)
    warehouse = await db.get(Warehouse, data.warehouse_id)
    if not plant or not warehouse:
        raise HTTPException(400, "Plant and warehouse must exist")
    count = len((await db.execute(select(DispatchOrder))).scalars().all())
    dispatch = DispatchOrder(dispatch_number=f"CF-{count + 1:05d}", **data.model_dump())
    db.add(dispatch)
    await db.commit()
    await db.refresh(dispatch)
    return dispatch


@router.get("/dispatches/{dispatch_id}")
async def get_dispatch(dispatch_id: int, db: AsyncSession = Depends(get_db), _=Depends(get_current_user)):
    dispatch = await db.get(DispatchOrder, dispatch_id)
    if not dispatch:
        raise HTTPException(404, "Dispatch not found")
    return dispatch


@router.patch("/dispatches/{dispatch_id}")
async def update_dispatch(dispatch_id: int, data: DispatchIn, db: AsyncSession = Depends(get_db), _=Depends(get_current_user)):
    dispatch = await db.get(DispatchOrder, dispatch_id)
    if not dispatch:
        raise HTTPException(404, "Dispatch not found")
    for key, value in data.model_dump().items():
        setattr(dispatch, key, value)
    await db.commit()
    await db.refresh(dispatch)
    return dispatch


@router.delete("/dispatches/{dispatch_id}")
async def delete_dispatch(dispatch_id: int, db: AsyncSession = Depends(get_db), _=Depends(get_current_user)):
    dispatch = await db.get(DispatchOrder, dispatch_id)
    if not dispatch:
        raise HTTPException(404, "Dispatch not found")
    await db.delete(dispatch)
    await db.commit()
    return {"message": "Dispatch deleted"}


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    lat1, lon1, lat2, lon2 = map(radians, (lat1, lon1, lat2, lon2))
    dlat, dlon = lat2 - lat1, lon2 - lon1
    a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    return 6371.0 * 2 * asin(sqrt(a))


@router.get("/compare/{dispatch_id}")
async def compare_dispatch(dispatch_id: int, db: AsyncSession = Depends(get_db), _=Depends(get_current_user)):
    dispatch = await db.get(DispatchOrder, dispatch_id)
    if not dispatch:
        raise HTTPException(404, "Dispatch not found")
    plant = await db.get(Plant, dispatch.plant_id)
    warehouse = await db.get(Warehouse, dispatch.warehouse_id)
    if not plant or not warehouse:
        raise HTTPException(400, "Dispatch locations are missing")
    road_distance = haversine_km(plant.latitude, plant.longitude, warehouse.latitude, warehouse.longitude) * 1.25
    rail_distance = road_distance * 0.92
    road_rate = (await db.execute(select(FreightRate).where(FreightRate.transportation_mode == "ROAD").limit(1))).scalar_one_or_none()
    rail_rate = (await db.execute(select(FreightRate).where(FreightRate.transportation_mode == "RAIL").limit(1))).scalar_one_or_none()
    road_factor = (await db.execute(select(EmissionFactor).where(EmissionFactor.transportation_mode == "ROAD").limit(1))).scalar_one_or_none()
    rail_factor = (await db.execute(select(EmissionFactor).where(EmissionFactor.transportation_mode == "RAIL").limit(1))).scalar_one_or_none()
    road_cost = dispatch.quantity_mt * road_distance * (road_rate.rate_per_mt_km if road_rate else 2.5)
    rail_cost = dispatch.quantity_mt * rail_distance * (rail_rate.rate_per_mt_km if rail_rate else 1.35) + (
        rail_rate.fixed_loading_charge + rail_rate.fixed_unloading_charge if rail_rate else 1400.0
    )
    road_emissions = dispatch.quantity_mt * road_distance * (road_factor.kg_co2_per_tonne_km if road_factor else 0.082)
    rail_emissions = dispatch.quantity_mt * rail_distance * (rail_factor.kg_co2_per_tonne_km if rail_factor else 0.027)
    road = {"mode": "ROAD", "distance_km": round(road_distance, 1), "cost": round(road_cost, 2), "cost_per_mt": round(road_cost / dispatch.quantity_mt, 2), "transit_hours": round(road_distance / 32, 1), "capacity_feasible": True, "emissions_kg": round(road_emissions, 1)}
    rail = {"mode": "RAIL", "distance_km": round(rail_distance, 1), "cost": round(rail_cost, 2), "cost_per_mt": round(rail_cost / dispatch.quantity_mt, 2), "transit_hours": round(rail_distance / 38 + 8, 1), "capacity_feasible": dispatch.quantity_mt <= 1200, "emissions_kg": round(rail_emissions, 1)}
    recommendation = "RAIL" if rail_emissions < road_emissions and rail_cost < road_cost else ("RAIL" if rail_cost < road_cost else "ROAD")
    return {"dispatch_id": dispatch.id, "assumption": "Illustrative Gujarat network estimates; not an actual freight tariff or railway schedule.", "road": road, "rail": rail, "recommendation": recommendation, "multimodal_supported": True}


@router.get("/inventory")
async def inventory(db: AsyncSession = Depends(get_db), _=Depends(get_current_user)):
    return (await db.execute(select(Inventory).order_by(Inventory.site_type, Inventory.site_id))).scalars().all()


@router.post("/inventory", status_code=201)
async def create_inventory(data: InventoryIn, db: AsyncSession = Depends(get_db), _=Depends(get_current_user)):
    row = Inventory(**data.model_dump())
    db.add(row)
    await db.commit()
    await db.refresh(row)
    return row


@router.patch("/inventory/{inventory_id}")
async def update_inventory(inventory_id: int, data: InventoryIn, db: AsyncSession = Depends(get_db), _=Depends(get_current_user)):
    row = await db.get(Inventory, inventory_id)
    if not row:
        raise HTTPException(404, "Inventory record not found")
    for key, value in data.model_dump().items():
        setattr(row, key, value)
    await db.commit()
    await db.refresh(row)
    return row


@router.delete("/inventory/{inventory_id}")
async def delete_inventory(inventory_id: int, db: AsyncSession = Depends(get_db), _=Depends(get_current_user)):
    row = await db.get(Inventory, inventory_id)
    if not row:
        raise HTTPException(404, "Inventory record not found")
    await db.delete(row)
    await db.commit()
    return {"message": "Inventory record deleted"}


@router.get("/emissions")
async def emissions(db: AsyncSession = Depends(get_db), _=Depends(get_current_user)):
    factors = (await db.execute(select(EmissionFactor))).scalars().all()
    dispatches = (await db.execute(select(DispatchOrder))).scalars().all()
    factor_map = {f.transportation_mode: f.kg_co2_per_tonne_km for f in factors}
    road_mt = sum(d.quantity_mt for d in dispatches if d.transportation_mode == "ROAD")
    rail_mt = sum(d.quantity_mt for d in dispatches if d.transportation_mode == "RAIL")
    return {
        "road": {"metric": "Estimated road emissions", "kg_co2_per_tonne_km": factor_map.get("ROAD", 0.082)},
        "rail": {"metric": "Estimated rail emissions", "kg_co2_per_tonne_km": factor_map.get("RAIL", 0.027)},
        "total_dispatch_mt": {"road": road_mt, "rail": rail_mt},
        "assumption": "Emissions are estimates using configurable kg CO2 per tonne-kilometre factors.",
    }
