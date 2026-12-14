"""Idempotent demo seed: users, one depot, 20 vehicles, ~150 orders.

Run:  python -m scripts.seed_data
Safe to run repeatedly — it no-ops if a depot already exists.

That idempotency matters because docker-entrypoint.sh runs this on EVERY
container start. Without the early exit, each restart would add another depot,
another twenty vans and another 150 orders.
"""
from __future__ import annotations

import asyncio
import random
from datetime import date

from sqlalchemy import func, select

from app.core.config import settings
from app.core.security import hash_password
from app.db.session import AsyncSessionLocal
from app.geospatial.queries import make_point
from app.models.depot import Depot
from app.models.enums import UserRole, VehicleStatus
from app.models.user import User
from app.models.vehicle import Vehicle
from app.models.cement import (
    CementProduct,
    DispatchOrder,
    EmissionFactor,
    FreightRate,
    Inventory,
    Plant,
    Warehouse,
)
from scripts.demo_geo import DEPOT
from scripts.generate_demo_orders import generate_orders

# (type, capacity_kg, capacity_volume). A deliberately MIXED fleet: a 30 kg bike
# and a 1500 kg truck in the same problem is what makes the solver's capacity
# dimension do interesting work — a uniform fleet would make every vehicle
# interchangeable and the assignment trivial.
VEHICLE_TYPES = [
    ("BIKE", 30, 0.3), ("MINI_VAN", 300, 3.0), ("VAN", 600, 6.0),
    ("VAN", 800, 8.0), ("TRUCK", 1500, 16.0),
]
# Twenty synthetic driver names, cycled to fill the fleet. Note the leading
# space on one entry, which is why the assignment below calls .strip().
DRIVERS = [
    "Ravi Kumar", "Sunil Yadav", "Amit Chauhan", "Deepak Rana", "Manoj Bisht",
    "Suresh Pillai", "Rakesh Jha", "Vinod Negi", "Ashok Mehta", "Pawan Saini",
    "Gopal Das", "Naveen Rawat", "Harish Goel", "Sanjay Dutt", "Mohan Lal",
    " Imran Khan", "Rajesh Nair", "Kunal Sethi", "Anil Kapadia", "Yogesh Tomar",
]


async def _seed_users(db) -> None:
    """Create the three demo logins, one per role, if they are missing.

    Checked and created individually — NOT covered by the depot guard below —
    so the accounts can be restored on an existing database if one is deleted.

    Credentials come from settings, so a deployment can override them rather
    than shipping with the documented defaults.
    """
    accounts = [
        (settings.demo_admin_email, "Ava Admin", settings.demo_admin_password, UserRole.ADMIN),
        (settings.demo_dispatcher_email, "Dev Dispatcher", settings.demo_dispatcher_password, UserRole.DISPATCHER),
        (settings.demo_viewer_email, "Vic Viewer", settings.demo_viewer_password, UserRole.VIEWER),
    ]
    for email, name, pw, role in accounts:
        exists = (await db.execute(select(User).where(User.email == email))).scalar_one_or_none()
        if not exists:
            # Hashed like any real password — the seed does not take a shortcut
            # that would leave these accounts different from a registered one.
            db.add(User(name=name, email=email, password_hash=hash_password(pw), role=role))
    await db.commit()


async def _seed_depot(db) -> Depot:
    """Create the single demo depot from the constants in demo_geo."""
    depot = Depot(
        name=DEPOT["name"],
        address=DEPOT["address"],
        latitude=DEPOT["latitude"],
        longitude=DEPOT["longitude"],
        # The PostGIS point as well as the floats, matching what
        # depot_service.create_depot would do.
        location=make_point(DEPOT["latitude"], DEPOT["longitude"]),
    )
    db.add(depot)
    await db.commit()
    # refresh to get the generated id, which the vehicles and orders need.
    await db.refresh(depot)
    return depot


async def _seed_vehicles(db, depot: Depot, rng: random.Random) -> None:
    """Create twenty vehicles at the depot, cycling through the type table."""
    for i in range(20):
        # Modulo so the five types repeat evenly — four of each.
        vtype, cap, vol = VEHICLE_TYPES[i % len(VEHICLE_TYPES)]
        db.add(
            Vehicle(
                # A plausible Delhi-style plate. Random rather than sequential,
                # so the demo does not look mechanically generated. (Nothing
                # guarantees uniqueness here; a collision would violate the
                # UNIQUE constraint, but with ~10^5 combinations over 20 rows it
                # is vanishingly unlikely.)
                registration_number=f"DL{rng.randint(1, 9)}C{rng.choice('ABXYZ')}{rng.randint(1000, 9999)}",
                # .strip() because one DRIVERS entry has a leading space.
                driver_name=DRIVERS[i % len(DRIVERS)].strip(),
                vehicle_type=vtype,
                capacity_kg=float(cap),
                capacity_volume=vol,
                current_load_kg=0.0,
                # AVAILABLE, so the optimizer will plan for them immediately.
                status=VehicleStatus.AVAILABLE,
                # Parked at the depot, which gives the map something to draw
                # before any simulation has run.
                current_latitude=depot.latitude,
                current_longitude=depot.longitude,
                home_depot_id=depot.id,
                # Varied ranges, so the solver's Distance dimension binds for
                # some vehicles and not others.
                max_route_distance_km=float(rng.choice([120, 150, 200, 250])),
            )
        )
    await db.commit()


async def _seed_cement_network(db) -> None:
    """Create a clearly synthetic Gujarat cement logistics demonstration network."""
    if (await db.execute(select(func.count(Plant.id)))).scalar_one():
        return

    plants = [
        Plant(name="Saurashtra Cement Plant", location="Vadodara, Gujarat", latitude=22.3072, longitude=73.1812, available_stock_mt=42000, production_capacity_mt=5000, dispatch_capacity_mt=3200, cement_grades="OPC 43, OPC 53, PPC"),
        Plant(name="Dwarka Cement Works", location="Dwarka, Gujarat", latitude=22.2394, longitude=68.9678, available_stock_mt=36000, production_capacity_mt=4200, dispatch_capacity_mt=2800, cement_grades="OPC 53, PPC"),
        Plant(name="Kutch Grinding Unit", location="Bhuj, Gujarat", latitude=23.2420, longitude=69.6669, available_stock_mt=28000, production_capacity_mt=3600, dispatch_capacity_mt=2400, cement_grades="OPC 43, PSC"),
    ]
    warehouses = [
        Warehouse(name="Ahmedabad Distribution Centre", location="Ahmedabad, Gujarat", latitude=23.0225, longitude=72.5714, storage_capacity_mt=18000, current_inventory_mt=9400, demand_mt=1600, reorder_threshold_mt=3000),
        Warehouse(name="Rajkot Warehouse", location="Rajkot, Gujarat", latitude=22.3039, longitude=70.8022, storage_capacity_mt=12000, current_inventory_mt=5100, demand_mt=1200, reorder_threshold_mt=2200),
        Warehouse(name="Surat Regional Warehouse", location="Surat, Gujarat", latitude=21.1702, longitude=72.8311, storage_capacity_mt=16000, current_inventory_mt=7800, demand_mt=1400, reorder_threshold_mt=2800),
        Warehouse(name="Gandhinagar Depot", location="Gandhinagar, Gujarat", latitude=23.2156, longitude=72.6369, storage_capacity_mt=9000, current_inventory_mt=4200, demand_mt=900, reorder_threshold_mt=1800),
    ]
    db.add_all(plants)
    db.add_all(warehouses)
    db.add_all([
        CementProduct(grade="OPC 43", description="Ordinary Portland Cement, 43-grade"),
        CementProduct(grade="OPC 53", description="Ordinary Portland Cement, 53-grade"),
        CementProduct(grade="PPC", description="Portland Pozzolana Cement"),
        CementProduct(grade="PSC", description="Portland Slag Cement"),
        FreightRate(transportation_mode="ROAD", rate_per_mt_km=2.50, fixed_loading_charge=350, fixed_unloading_charge=350),
        FreightRate(transportation_mode="RAIL", rate_per_mt_km=1.35, fixed_loading_charge=700, fixed_unloading_charge=700),
        EmissionFactor(transportation_mode="ROAD", kg_co2_per_tonne_km=0.082),
        EmissionFactor(transportation_mode="RAIL", kg_co2_per_tonne_km=0.027),
    ])
    await db.flush()
    for i, warehouse in enumerate(warehouses):
        db.add(Inventory(site_type="WAREHOUSE", site_id=warehouse.id, cement_grade=["OPC 43", "OPC 53", "PPC", "PSC"][i % 4], available_stock_mt=warehouse.current_inventory_mt, reserved_stock_mt=800, dispatched_stock_mt=1200, incoming_stock_mt=1800, storage_capacity_mt=warehouse.storage_capacity_mt))
    for i, warehouse in enumerate(warehouses):
        plant = plants[i % len(plants)]
        db.add(DispatchOrder(
            dispatch_number=f"CF-{i + 1:05d}",
            plant_id=plant.id,
            warehouse_id=warehouse.id,
            cement_grade=["OPC 43", "OPC 53", "PPC", "PSC"][i % 4],
            quantity_mt=[420, 560, 310, 680][i],
            transportation_mode=["ROAD", "RAIL", "ROAD", "MULTIMODAL"][i],
            priority=["HIGH", "NORMAL", "NORMAL", "URGENT"][i],
            planned_dispatch_date=date(2026, 12, 14),
            expected_delivery_date=date(2026, 12, 16),
            status=["IN TRANSIT", "PLANNED", "DELIVERED", "PENDING"][i],
        ))
    await db.commit()


async def seed() -> None:
    """Seed the database. Safe to call repeatedly."""
    # A FIXED seed, so every fresh database gets the identical fleet. That is
    # what makes a screenshot, a benchmark or a bug report reproducible.
    rng = random.Random(42)

    async with AsyncSessionLocal() as db:
        # Users first and unconditionally — see _seed_users.
        await _seed_users(db)
        await _seed_cement_network(db)

        # THE IDEMPOTENCY GUARD. A depot's existence stands in for "this
        # database has already been seeded", because the depot is created first
        # of the three and everything else hangs off it.
        #
        # Coarse but adequate: it does mean a database seeded and then emptied of
        # orders will not be re-filled while its depot remains.
        existing_depot = (await db.execute(select(func.count(Depot.id)))).scalar_one()
        if existing_depot:
            print("[seed] Depot already present — skipping fleet/order seed (idempotent).")
            return

        depot = await _seed_depot(db)
        await _seed_vehicles(db, depot, rng)

    # Orders are generated AFTER the session closes, because generate_orders
    # opens its own. A different seed (7) from the fleet's 42, so the two
    # datasets are independent rather than correlated.
    order_count = random.Random(7).randint(140, 170)
    await generate_orders(order_count, depot.id, seed=7)
    print(f"[seed] Seeded users, 1 depot, 20 vehicles, {order_count} orders.")


if __name__ == "__main__":
    asyncio.run(seed())
