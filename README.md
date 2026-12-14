# CementFlow

## AI-Powered Cement Logistics & Dispatch Optimizer

CementFlow is a full-stack cement logistics planning system developed as a third-year B.Tech CSE (AI & ML) project by **Dhruv Rathod**. It combines dispatch management, fleet and inventory information, road-versus-rail cost comparison, Google OR-Tools route optimization, geospatial mapping, and logistics analytics.

The supplied Gujarat locations and freight assumptions are synthetic demonstration data. 

## Problem Statement

Cement transportation has high costs, variable capacity, plant-to-warehouse allocation challenges, vehicle and delivery-window constraints, inventory coordination requirements, and significant emissions. Manual planning makes it difficult to compare alternatives consistently.

## Proposed Solution

CementFlow provides a central interface for dispatch planning and uses a FastAPI backend and PostgreSQL database for persistent records. A React dashboard presents operational KPIs and maps; an OR-Tools engine creates capacity- and time-window-aware plans; a separate comparison engine estimates road and rail alternatives.

## Objectives

- Manage cement plants, warehouses, products, inventory and dispatches.
- Compare road and rail transportation cost, time, capacity and estimated emissions.
- Allocate fleet and routes using constraint-based optimization.
- Visualize routes and simulated live operations.
- Provide delivery, fleet, expenditure and emissions analytics.
- Produce an understandable third-year engineering project with reproducible demo data.

## Key Features

- Executive logistics overview with backend-calculated KPIs.
- Plant and warehouse management.
- Paginated dispatch management with search and status filters.
- Road, rail and multimodal comparison estimates.
- Google OR-Tools vehicle routing optimization.
- Fleet registration and availability.
- PostGIS geospatial support and OpenStreetMap/Leaflet visualization.
- Simulated live vehicle movement over WebSockets.
- Inventory and stock-alert data.
- Configurable emission factors and estimated emissions.
- CSV and API-based reporting surfaces.
- JWT authentication and role-based API authorization.

## Technology Stack

| Area | Technology |
|---|---|
| Frontend | React 19, TypeScript, Vite, Tailwind CSS, Recharts, Leaflet |
| Backend | Python, FastAPI, SQLAlchemy, Pydantic |
| Database | PostgreSQL 16, PostGIS |
| Optimization | Google OR-Tools |
| Cache/realtime | Redis, WebSockets |
| Infrastructure | Docker, Docker Compose, Nginx |

## System Architecture

```
React/Vite frontend
        |
      HTTP / WebSocket
        |
FastAPI route and service layer
        |
SQLAlchemy async ORM -> PostgreSQL/PostGIS
        |
Redis cache
        |
OR-Tools routing solver
```

The inherited CementFlow implementation provides the application shell, authentication, service/route separation, ORM patterns, geospatial queries, optimization engine, simulation engine and WebSocket infrastructure. Cement-specific modules extend this foundation.

## Project Structure

```
CementFlow/
├── backend/
│   ├── app/
│   │   ├── api/routes/
│   │   ├── core/
│   │   ├── db/
│   │   ├── geospatial/
│   │   ├── models/
│   │   ├── optimization/
│   │   ├── services/
│   │   ├── simulation/
│   │   └── websocket/
│   ├── alembic/
│   ├── scripts/
│   └── tests/
├── frontend/
│   └── src/
│       ├── api/
│       ├── components/
│       ├── pages/
│       ├── stores/
│       └── types/
└── docker-compose.yml
```

## Application Modules

1. **Overview** — dispatch and logistics KPIs and charts.
2. **Dispatch Management** — cement dispatch CRUD, search and status filtering.
3. **Logistics Comparison** — road versus rail estimated cost, time, capacity and emissions.
4. **Plants & Warehouses** — Gujarat network, stock, capacity and demand.
5. **Fleet Management** — registrations, vehicle types, capacity and availability.
6. **Logistics Optimizer** — OR-Tools route plans and optimization history.
7. **Live Operations** — route visualization and clearly labelled simulated movement.
8. **Inventory Management** — available, reserved, dispatched and incoming cement stock.
9. **Emissions Intelligence** — configurable tonne-kilometre emission factors.
10. **Analytics & Reports** — backend aggregates and report exports.
11. **About / Settings** — project details and session settings.

## Road vs Rail Methodology

The comparison endpoint calculates Haversine-derived road and rail distances, applies configurable illustrative freight rates, loading/unloading charges, transit assumptions and emission factors. It reports capacity feasibility and a recommendation based on cost and emissions. Figures are labelled as estimates; they are not actual Adani Cement tariffs or railway schedules.

Supported modes are **ROAD**, **RAIL**, and **MULTIMODAL**. Multimodal is recorded and available for future route-segment expansion.

## OR-Tools Implementation

The existing optimization implementation builds a capacity- and time-window-aware Vehicle Routing Problem. It supports:

- Vehicle capacity and route distance constraints.
- Pending dispatch/order allocation.
- Priority-weighted unassigned penalties.
- Delivery windows and per-stop service time.
- Original-plan versus optimized-plan comparison.
- Baseline and measured cost savings.

## Database Entities

Core inherited entities include users, depots, delivery orders, vehicles, routes, route stops, telemetry and optimization runs. Cement-specific entities include plants, warehouses, cement products, inventory, dispatch orders, freight rates and emission factors.

Alembic migrations remain in `backend/alembic/versions`.

## API Documentation

With the backend running, open:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
- Health: `http://localhost:8000/health`

Important route groups include `/api/v1/auth`, `/api/v1/dashboard`, `/api/v1/orders`, `/api/v1/vehicles`, `/api/v1/optimization`, `/api/v1/analytics`, `/api/v1/cement/plants`, `/api/v1/cement/warehouses`, `/api/v1/cement/dispatches`, `/api/v1/cement/compare/{id}`, `/api/v1/cement/inventory`, and `/api/v1/cement/emissions`.

## Prerequisites

- Docker Desktop (recommended)
- Alternatively Python 3.12, Node.js 20+, PostgreSQL/PostGIS and Redis

## Environment Configuration

```bash
cp .env.example .env
```

Set database, Redis, JWT, CORS and demo credentials in `.env`. Never commit real secrets. The default demo accounts are documented in `.env.example`.

## Backend Setup

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
alembic upgrade head
python -m scripts.seed_data
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

## Docker Setup

```bash
docker compose up --build
```

Services:

- Frontend: `http://localhost:5173`
- Backend: `http://localhost:8000`
- API docs: `http://localhost:8000/docs`

## Demo Data

The seed script creates:

- Synthetic cement plants and warehouses in Gujarat.
- Four cement grades.
- Freight rates and illustrative emission factors.
- Warehouse inventory records.
- Synthetic dispatch orders.
- Existing inherited demo users, fleet and geospatial delivery data.

Demo vehicle movement is a simulation, not live GPS.

## Sample Screenshots

Run the Docker stack or local development servers, then capture the Overview, Dispatch Management,
Logistics Comparison, Live Operations and Analytics screens for the project report.
Screenshot files are not committed in this workspace yet.

## Testing

Backend:

```bash
cd backend
pytest
```

Frontend:

```bash
cd frontend
npm run check
npm run build
```

Docker validation:

```bash
docker compose config
docker compose up --build
```

## Known Limitations

- The public OSRM service is optional; fallback routing is geometric.
- Vehicle GPS and railway schedules are not real-time or production sources.
- Plant/warehouse CRUD is implemented; inventory editing can be extended through the API.
- Multimodal transport is represented as a dispatch mode but does not yet split a shipment into independent rail and road legs.
- Freight tariffs are illustrative, configurable assumptions.
- The current OR-Tools implementation does not model every cement plant-to-warehouse constraint.

## Future Enhancements

- True multimodal route segments.
- Mill/plant-grade production planning.
- Real carrier and railway integration.
- Demand forecasting and safety-stock models.
- Event-driven inventory reservations.
- Mobile driver interface.
- Advanced emissions and scope reporting.
- Production-ready identity providers and audit logs.

## Academic Project Information

**Project:** CementFlow — AI-Powered Cement Logistics & Dispatch Optimizer  
**Category:** Full-Stack Development / Logistics Optimization / Applied AI & Operations Research  
**Academic context:** Third-Year B.Tech — Computer Science and Engineering (AI & ML)

## Developed By

**Dhruv Rathod**

- GitHub: https://github.com/dhruvrathod45
- Repository: https://github.com/dhruvrathod45/CementFlow
- Portfolio: https://dhruvportfolio-nu.vercel.app/

This is a student academic project, not a production enterprise system or an endorsement by any cement manufacturer.


