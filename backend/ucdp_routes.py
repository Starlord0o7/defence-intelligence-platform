from fastapi import APIRouter, HTTPException, Query

import ucdp_service


router = APIRouter(
    prefix="/ucdp",
    tags=["UCDP India Events"]
)


def handle_data_error(error):
    raise HTTPException(
        status_code=503,
        detail=str(error)
    )


@router.get("/summary")
def ucdp_summary():
    try:
        return ucdp_service.get_summary()
    except FileNotFoundError as error:
        handle_data_error(error)


@router.get("/events")
def ucdp_events(
    limit: int = Query(default=50, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    state: str | None = None,
    category: str | None = None,
    year: int | None = None,
    search: str | None = None,
):
    try:
        return ucdp_service.get_events(
            limit=limit,
            offset=offset,
            state=state,
            category=category,
            year=year,
            search=search,
        )
    except FileNotFoundError as error:
        handle_data_error(error)


@router.get("/states")
def ucdp_states():
    try:
        return {"states": ucdp_service.get_states()}
    except FileNotFoundError as error:
        handle_data_error(error)


@router.get("/years")
def ucdp_years():
    try:
        return {"years": ucdp_service.get_years()}
    except FileNotFoundError as error:
        handle_data_error(error)


@router.get("/categories")
def ucdp_categories():
    try:
        return {
            "categories": ucdp_service.get_categories()
        }
    except FileNotFoundError as error:
        handle_data_error(error)
