# Vehicle Management API

**Author:** Lola Sapaeva

## About

This project was developed for the Apollo Engineering Coding Assessment. It is a REST API that allows users to create, retrieve, update, and delete vehicle records using a SQLite database.

## Technologies Used

- Python 3.14
- FastAPI
- SQLAlchemy
- SQLite
- Pydantic
- Uvicorn
- Pytest

## Installation

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
python3 -m pip install -r requirements.txt
```

## Running the Application

```bash
python3 -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

The application runs at `http://127.0.0.1:8000`.

The database is automatically created when the application starts.

## API Endpoints

| Method | Endpoint | Description | Status |
|---|---|---|---|
| GET | `/vehicle` | Get all vehicles | 200 |
| POST | `/vehicle` | Create a vehicle | 201 |
| GET | `/vehicle/{vin}` | Get a specific vehicle | 200 |
| PUT | `/vehicle/{vin}` | Update a vehicle | 200 |
| DELETE | `/vehicle/{vin}` | Delete a vehicle | 204 |

## Example Usage

Create a vehicle:

```bash
curl -i -X POST http://127.0.0.1:8000/vehicle \
-H "Content-Type: application/json" \
-d '{
    "vin": "1HGCM82633A004352",
    "manufacturer_name": "Honda",
    "description": "Silver sedan",
    "horse_power": 192,
    "model_name": "Accord",
    "model_year": 2024,
    "purchase_price": 28500.00,
    "fuel_type": "Gasoline"
}'
```

Retrieve all vehicles:

```bash
curl -i http://127.0.0.1:8000/vehicle
```

Retrieve a specific vehicle:

```bash
curl -i http://127.0.0.1:8000/vehicle/1HGCM82633A004352
```

Delete a vehicle:

```bash
curl -i -X DELETE http://127.0.0.1:8000/vehicle/1HGCM82633A004352
```

## Error Handling

- 400: Malformed JSON
- 404: Vehicle not found
- 422: Invalid attributes or duplicate VIN

## Testing

Run all automated tests:

```bash
python3 -m pytest -v
```

The project contains 23 automated tests covering CRUD operations, VIN uniqueness, case sensitivity, and error handling.

All 23 tests passed with no warnings in the local development environment.

Tests use a separate in-memory database to avoid modifying application data.

## Project Structure

- `main.py`: API endpoints and error handling
- `database.py`: Database configuration
- `models.py`: Database models
- `schemas.py`: Data validation
- `crud.py`: Database operations
- `tests/`: Automated tests

## Design Decisions and Assumptions

- VINs are unique and case-insensitive.
- VINs must contain 17 characters, excluding I, O, and Q.
- Vehicle IDs are automatically generated and not reused.
- All vehicle attributes are required.
- Horsepower and purchase price must be nonnegative.
- Model years must be between 1886 and 2100.
- Purchase prices support two decimal places and up to 12 total digits.
- Purchase prices are returned as JSON strings.
- PUT replaces all vehicle attributes while preserving the ID.
- VINs can be updated if the replacement VIN is unique.
- DELETE permanently removes the vehicle.

## Limitations

SQLite does not guarantee exact fixed-precision decimal storage. The application is designed for local use and does not include authentication.