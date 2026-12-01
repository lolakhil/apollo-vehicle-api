from sqlalchemy import Column, Integer, String, Numeric
from app.database import Base


# represents a vehicle record in the database
class Vehicle(Base):
    __tablename__ = "vehicles"

    # prevent previously deleted IDs from being reused
    __table_args__ = {"sqlite_autoincrement": True}

    # unique identifier, system gen
    id = Column(Integer, primary_key=True, autoincrement=True)

    # case-insensitive VIN uniqueness at the database level
    vin = Column(
        String(17, collation="NOCASE"),
        unique=True,
        nullable=False
    )

    manufacturer_name = Column(String, nullable=False)
    description = Column(String, nullable=False)
    horse_power = Column(Integer, nullable=False)
    model_name = Column(String, nullable=False)
    model_year = Column(Integer, nullable=False)

    # support up to 12 total digits and 2 decimal places
    purchase_price = Column(Numeric(12, 2), nullable=False)

    fuel_type = Column(String, nullable=False)