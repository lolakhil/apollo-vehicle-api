from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder

from fastapi import FastAPI, Depends, HTTPException, status, Response
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import Base, engine, get_db
from app.models import Vehicle
from app.schemas import VehicleResponse, VehicleCreate, VehicleUpdate
from app import crud

# create database tables if they do not already exist
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Vehicle API")


# distinguish malformed JSON from invalid vehicle attributes
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    errors = exc.errors()

    # return HTTP 400 when the request contains malformed JSON
    for error in errors:
        if error["type"] == "json_invalid":
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"detail": "Malformed JSON request"}
            )

    # return HTTP 422 when vehicle attributes fail validation
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content={"detail": jsonable_encoder(errors)}
    )


# confirm that the application is running
@app.get("/")
def root():
    return {"message": "Vehicle API is running"}


# retrieve all vehicles stored in the database
@app.get("/vehicle", response_model=list[VehicleResponse])
def get_vehicles(db: Session = Depends(get_db)):
    return crud.get_vehicles(db)


# create a vehicle and return the generated record
@app.post(
    "/vehicle",
    response_model=VehicleResponse,
    status_code=status.HTTP_201_CREATED
)
def create_vehicle(vehicle: VehicleCreate, db: Session = Depends(get_db)):
    try:
        return crud.create_vehicle(db, vehicle)

    except IntegrityError:
        # Roll back the failed transaction when a duplicate VIN is detected.
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="A vehicle with this VIN already exists"
        )


# retrieve a specific vehicle using its VIN
@app.get("/vehicle/{vin}", response_model=VehicleResponse)
def get_vehicle(vin: str, db: Session = Depends(get_db)):
    vehicle = crud.get_vehicle_by_vin(db, vin)

    if vehicle is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vehicle not found"
        )

    return vehicle


# replace the attributes of an existing vehicle
@app.put("/vehicle/{vin}", response_model=VehicleResponse)
def update_vehicle(
    vin: str,
    vehicle: VehicleUpdate,
    db: Session = Depends(get_db)
):
    try:
        updated_vehicle = crud.update_vehicle(db, vin, vehicle)

        # return 404 if the requested vehicle does not exist
        if updated_vehicle is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Vehicle not found"
            )

        return updated_vehicle

    except IntegrityError:
        # undo the update if the replacement VIN already exists
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="A vehicle with this VIN already exists"
        )


# delete a vehicle using its VIN
@app.delete("/vehicle/{vin}", status_code=status.HTTP_204_NO_CONTENT)
def delete_vehicle(vin: str, db: Session = Depends(get_db)):
    deleted = crud.delete_vehicle(db, vin)

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vehicle not found"
        )

    # a successful deletion returns no response body
    return Response(status_code=status.HTTP_204_NO_CONTENT)