from decimal import Decimal
from pydantic import BaseModel, Field, ConfigDict


# shared vehicle attributes and validation rules
class VehicleBase(BaseModel):

    # remove leading and trailing whitespace from strings
    model_config = ConfigDict(str_strip_whitespace=True)

    # VIN must contain 17 characters, excluding I, O, and Q
    vin: str = Field(
        min_length=17,
        max_length=17,
        pattern=r"^[A-HJ-NPR-Za-hj-npr-z0-9]{17}$"
    )

    manufacturer_name: str = Field(min_length=1)
    description: str = Field(min_length=1)

    # require a nonnegative integer without type coercion
    horse_power: int = Field(ge=0, strict=True)

    model_name: str = Field(min_length=1)

    # restrict model years to a reasonable range
    model_year: int = Field(ge=1886, le=2100, strict=True)

    # validate nonnegative prices with up to two decimal places
    purchase_price: Decimal = Field(
        ge=0,
        max_digits=12,
        decimal_places=2
    )

    fuel_type: str = Field(min_length=1)


# schema used when creating a vehicle
class VehicleCreate(VehicleBase):
    pass


# schema used when replacing an existing vehicle
class VehicleUpdate(VehicleBase):
    pass


# schema returned to the client, including the generated ID
class VehicleResponse(VehicleBase):
    id: int

    # allow Pydantic to read attributes from SQLAlchemy objects
    model_config = ConfigDict(from_attributes=True)