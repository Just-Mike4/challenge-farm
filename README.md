# TRACE Farm Registration API

This project implements a FastAPI endpoint for the TRACE data ingestion pipeline challenge.
It accepts GPS-anchored farm registrations from field agents, validates each field with clear feedback, detects duplicate submissions, and stores successful entries in an in-memory dictionary.

## Endpoint

- `POST /api/v1/farms/register`

## What The App Does

1. Validates incoming farm registration payloads using Pydantic validators.
2. Enforces domain rules:
- `farmer_name` length between 2 and 100
- `farmer_id` format `NG-XXXXXXXXXX` (10 digits)
- `latitude` in range `-90..90`
- `longitude` in range `-180..180`
- `farm_size_hectares` greater than 0 and less than 10000
- `commodity` in `cocoa`, `cashew`, `coffee`, `shea`, `sesame`
- `submitted_at` as ISO 8601 datetime
3. Returns descriptive validation errors as structured JSON (field + message).
4. Detects duplicate `farmer_id` and returns `409 Conflict`.
5. On success, returns `201 Created` with:
- Generated `farm_id` (UUID)
- Full submitted and enriched record (`data`)
- `passport_status` set to `PENDING`
- `created_at` timestamp

## Approach

- **Validation layer**: Pydantic model-level field validators enforce all input constraints.
- **Error clarity**: A custom FastAPI handler for `RequestValidationError` converts raw validation output into user-friendly field-level messages.
- **Duplicate handling**: A simple `farmers_db` in-memory store keyed by `farmer_id` allows fast duplicate detection for this coding task.
- **Test-first confidence**: Pytest test cases cover success and required failure paths.

## Project Structure

```text
Farmily/
  app/
    main.py
  tests/
    test_farm_registration.py
  pytest.ini
  requirements.txt
  README.md
```

## Example Request

```json
{
  "farmer_name": "Kwame Mensah",
  "farmer_id": "NG-1234567890",
  "latitude": 6.5,
  "longitude": 3.3,
  "farm_size_hectares": 5.0,
  "commodity": "cocoa",
  "agent_id": "AGENT-001",
  "submitted_at": "2024-01-15T10:30:00"
}
```

## Notes

- Storage is intentionally in-memory for this challenge and resets when the process restarts.


**Run via** : python -m uvicorn app.main:app --reload


**Test via** : python -m pytest