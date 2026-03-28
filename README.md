# InsightWise Item API

A scalable, testable REST API built with **FastAPI** for managing Items.

## Setup

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

API docs available at: `http://localhost:8000/docs`

## Run Tests

```bash
python -m pytest
```

---

## Architecture

```
app/
├── main.py              # App entry point, router registration
├── api/
│   └── items.py         # Route handlers (thin — delegate to services)
├── core/
│   ├── auth.py          # Bearer token auth dependency
│   ├── crud.py          # Generic CRUDBase[T] — reusable for any model
│   ├── database.py      # SQLAlchemy engine + get_db() dependency
│   ├── events.py        # pyee pub/sub event bus
│   └── logging_config.py
├── models/
│   └── item.py          # SQLAlchemy ORM model
├── schemas/
│   └── item.py          # Pydantic schemas (camelCase <-> snake_case)
├── services/
│   ├── geo.py           # Postcode API + direction calculation
│   └── item.py          # Business logic (create/update/delete rules)
└── tests/
    ├── conftest.py      # Fixtures: test DB, client, mocks
    ├── test_auth.py
    ├── test_items.py
    ├── test_geo.py
    └── test_events.py
```

### Key Design Decisions

**1. Generic CRUD (`core/crud.py`)**  
`CRUDBase[T]` is a typed generic class. Any new model (e.g. `Order`) gets full CRUD by doing `crud_order = CRUDBase(Order)`. No duplicated DB code.

**2. camelCase ↔ snake_case via Pydantic**  
`AppBaseModel` uses `alias_generator=to_camel`. FastAPI automatically reads camelCase from requests and writes camelCase to responses. No manual conversion code needed anywhere.

**3. Thin Routes, Fat Services**  
Routes only handle HTTP concerns (status codes, dependency injection). Business logic (start date validation, name-in-users check) lives in the service layer, making it easy to test without HTTP.

**4. Pub/Sub with pyee**  
Side effects (logging, future notifications) are decoupled from business logic using an `EventEmitter`. Services `emit()` events; handlers react independently.

**5. Auth as a Dependency**  
`require_auth` is a FastAPI dependency injected per-route. Swapping to real JWT validation requires changing only this one function.

## Extending the App

To add a new resource (e.g. `Order`):

1. Add ORM model in `models/order.py`
2. Add Pydantic schemas in `schemas/order.py`
3. Add service logic in `services/order.py` using `CRUDBase(Order)`
4. Add router in `api/orders.py`
5. Register router in `main.py`

