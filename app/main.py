from datetime import datetime, timezone, timedelta
import re
import uuid

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, field_validator

app = FastAPI(title="TRACE Farm Registration API")

# In-memory store for this challenge.
farmers_db: dict[str, dict] = {}

VALID_COMMODITIES = {"cocoa", "cashew", "coffee", "shea", "sesame"}
FARMER_ID_PATTERN = re.compile(r"^NG-\d{10}$")


class FarmRegistration(BaseModel):
    farmer_name: str
    farmer_id: str
    latitude: float
    longitude: float
    farm_size_hectares: float
    commodity: str
    agent_id: str
    submitted_at: datetime

    @field_validator("farmer_name")
    @classmethod
    def validate_farmer_name(cls, value: str) -> str:
        if not (2 <= len(value) <= 100):
            raise ValueError("farmer_name must be between 2 and 100 characters")
        return value

    @field_validator("farmer_id")
    @classmethod
    def validate_farmer_id(cls, value: str) -> str:
        if not FARMER_ID_PATTERN.match(value):
            raise ValueError("farmer_id must match format NG-XXXXXXXXXX (10 digits)")
        return value

    @field_validator("latitude")
    @classmethod
    def validate_latitude(cls, value: float) -> float:
        if not (-90 <= value <= 90):
            raise ValueError("latitude must be between -90 and 90")
        return value

    @field_validator("longitude")
    @classmethod
    def validate_longitude(cls, value: float) -> float:
        if not (-180 <= value <= 180):
            raise ValueError("longitude must be between -180 and 180")
        return value

    @field_validator("farm_size_hectares")
    @classmethod
    def validate_farm_size(cls, value: float) -> float:
        if not (0 < value < 10000):
            raise ValueError("farm_size_hectares must be greater than 0 and less than 10000")
        return value

    @field_validator("commodity")
    @classmethod
    def validate_commodity(cls, value: str) -> str:
        commodity = value.lower()
        if commodity not in VALID_COMMODITIES:
            raise ValueError(f"commodity must be one of: {sorted(VALID_COMMODITIES)}")
        return commodity


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    errors: list[dict[str, str]] = []
    for err in exc.errors():
        loc = [str(part) for part in err.get("loc", []) if part != "body"]
        field = ".".join(loc) if loc else "request"
        message = err.get("msg", "Invalid value")
        errors.append({"field": field, "message": message})

    return JSONResponse(
        status_code=422,
        content={
            "detail": "Validation failed. Check the errors field for specific fixes.",
            "errors": errors,
        },
    )


@app.post("/api/v1/farms/register", status_code=201)
def register_farm(data: FarmRegistration) -> dict:
    if data.farmer_id in farmers_db:
        raise HTTPException(
            status_code=409,
            detail=f"farmer_id '{data.farmer_id}' is already registered. Duplicate submission detected.",
        )

    farm_id = str(uuid.uuid4())
    wat_tz = timezone(timedelta(hours=1))
    created_at = datetime.now(wat_tz).isoformat()

    record = {
        **data.model_dump(),
        "farm_id": farm_id,
        "passport_status": "PENDING",
        "created_at": created_at,
        "submitted_at": data.submitted_at.isoformat(),
    }

    farmers_db[data.farmer_id] = record

    return {
        "farm_id": farm_id,
        "data": record,
        "passport_status": "PENDING",
        "created_at": created_at,
    }
