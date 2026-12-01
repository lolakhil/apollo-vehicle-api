from sqlalchemy.orm import Session
from app.models import Vehicle
from app.schemas import VehicleCreate, VehicleUpdate


# retrieve all vehicle records
def get_vehicles(db: Session):
    return db.query(Vehicle).all()


# retrieve a vehicle by its case-insensitive VIN
def get_vehicle_by_vin(db: Session, vin: str):
    return db.query(Vehicle).filter(Vehicle.vin == vin).first()


# create and store a new vehicle
def create_vehicle(db: Session, vehicle: VehicleCreate):

    # convert the validated request into a SQLAlchemy object
    db_vehicle = Vehicle(**vehicle.model_dump())

    db.add(db_vehicle)
    db.commit()

    # retrieve database values including the ID
    db.refresh(db_vehicle)

    return db_vehicle


# update an existing vehicle while preserving its ID
def update_vehicle(db: Session, vin: str, vehicle: VehicleUpdate):
    db_vehicle = get_vehicle_by_vin(db, vin)

    # return None if the requested vehicle does not exist
    if db_vehicle is None:
        return None

    # replace existing attributes with the validated request values
    for key, value in vehicle.model_dump().items():
        setattr(db_vehicle, key, value)

    db.commit()
    db.refresh(db_vehicle)

    return db_vehicle


# permanently delete a vehicle from the database
def delete_vehicle(db: Session, vin: str):
    db_vehicle = get_vehicle_by_vin(db, vin)

    if db_vehicle is None:
        return False

    db.delete(db_vehicle)
    db.commit()

    return True