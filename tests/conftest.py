import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app


# provide an isolated database and API client for each test
@pytest.fixture

def client():

    # use an in-memory database instead of modifying application data
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    TestingSessionLocal = sessionmaker(
        bind=test_engine,
        autoflush=False
    )

    # create tables in the temporary database
    Base.metadata.create_all(bind=test_engine)

    # replace the application's normal database session
    def override_get_db():
        db = TestingSessionLocal()

        try:
            yield db
        finally:
            db.close()

    # redirect API requests to the testing database
    app.dependency_overrides[get_db] = override_get_db

    try:
        # allow tests to send requests without running Uvicorn
        with TestClient(app) as test_client:
            yield test_client

    finally:
        # restore dependencies and release testing resources
        app.dependency_overrides.clear()
        Base.metadata.drop_all(bind=test_engine)
        test_engine.dispose()


# reusable valid vehicle data for automated tests
@pytest.fixture
def sample_vehicle():
    return {
        "vin": "1HGCM82633A004352",
        "manufacturer_name": "Honda",
        "description": "Silver sedan",
        "horse_power": 192,
        "model_name": "Accord",
        "model_year": 2024,
        "purchase_price": "28500.00",
        "fuel_type": "Gasoline"
    }