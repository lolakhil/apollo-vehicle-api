# Basic CRUD operation tests

def test_get_empty_vehicles(client):
    response = client.get("/vehicle")

    assert response.status_code == 200
    assert response.json() == []


def test_create_vehicle(client):
    vehicle = {
        "vin": "1HGCM82633A004352",
        "manufacturer_name": "Honda",
        "description": "Silver sedan",
        "horse_power": 192,
        "model_name": "Accord",
        "model_year": 2024,
        "purchase_price": "28500.00",
        "fuel_type": "Gasoline"
    }

    response = client.post("/vehicle", json=vehicle)

    assert response.status_code == 201

    data = response.json()

    assert data["id"] == 1
    assert data["vin"] == vehicle["vin"]
    assert data["manufacturer_name"] == vehicle["manufacturer_name"]
    assert data["description"] == vehicle["description"]
    assert data["horse_power"] == vehicle["horse_power"]
    assert data["model_name"] == vehicle["model_name"]
    assert data["model_year"] == vehicle["model_year"]
    assert data["purchase_price"] == vehicle["purchase_price"]
    assert data["fuel_type"] == vehicle["fuel_type"]

def test_get_empty_vehicles(client):
    response = client.get("/vehicle")

    assert response.status_code == 200
    assert response.json() == []


def test_create_vehicle(client, sample_vehicle):
    response = client.post("/vehicle", json=sample_vehicle)

    assert response.status_code == 201

    data = response.json()

    assert isinstance(data["id"], int)

    for key, value in sample_vehicle.items():
        assert data[key] == value


def test_get_all_vehicles(client, sample_vehicle):
    client.post("/vehicle", json=sample_vehicle)

    response = client.get("/vehicle")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["vin"] == sample_vehicle["vin"]


def test_get_vehicle_by_vin(client, sample_vehicle):
    client.post("/vehicle", json=sample_vehicle)

    vin = sample_vehicle["vin"]
    response = client.get(f"/vehicle/{vin}")

    assert response.status_code == 200
    assert response.json()["vin"] == vin


def test_update_vehicle(client, sample_vehicle):
    created = client.post("/vehicle", json=sample_vehicle)
    original_id = created.json()["id"]

    vin = sample_vehicle["vin"]

    updated_data = sample_vehicle.copy()
    updated_data["description"] = "Black sedan"
    updated_data["horse_power"] = 250
    updated_data["purchase_price"] = "30000.00"

    response = client.put(
        f"/vehicle/{vin}",
        json=updated_data
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == original_id
    assert data["description"] == "Black sedan"
    assert data["horse_power"] == 250
    assert data["purchase_price"] == "30000.00"


def test_delete_vehicle(client, sample_vehicle):
    client.post("/vehicle", json=sample_vehicle)

    vin = sample_vehicle["vin"]
    response = client.delete(f"/vehicle/{vin}")

    assert response.status_code == 204
    assert response.content == b""

    response = client.get(f"/vehicle/{vin}")

    assert response.status_code == 404

# VIN uniqueness and case-insensitive lookup tests
def test_case_insensitive_vin(client, sample_vehicle):
    client.post("/vehicle", json=sample_vehicle)

    vin = sample_vehicle["vin"].lower()

    response = client.get(f"/vehicle/{vin}")

    assert response.status_code == 200
    assert response.json()["vin"] == sample_vehicle["vin"]

def test_duplicate_vin(client, sample_vehicle):
    first = client.post("/vehicle", json=sample_vehicle)
    assert first.status_code == 201

    duplicate = sample_vehicle.copy()
    duplicate["vin"] = sample_vehicle["vin"].lower()

    response = client.post("/vehicle", json=duplicate)

    assert response.status_code == 422
    assert response.json()["detail"] == \
        "A vehicle with this VIN already exists"

    assert len(client.get("/vehicle").json()) == 1

def test_unique_ids(client, sample_vehicle):
    first = client.post("/vehicle", json=sample_vehicle)

    second_vehicle = sample_vehicle.copy()
    second_vehicle["vin"] = "1HGCM82633A004353"

    second = client.post("/vehicle", json=second_vehicle)

    assert first.status_code == 201
    assert second.status_code == 201
    assert first.json()["id"] != second.json()["id"]

def test_get_nonexistent_vehicle(client):
    response = client.get("/vehicle/1HGCM82633A004352")

    assert response.status_code == 404
    assert response.json()["detail"] == "Vehicle not found"

def test_update_nonexistent_vehicle(client, sample_vehicle):
    vin = sample_vehicle["vin"]

    response = client.put(
        f"/vehicle/{vin}",
        json=sample_vehicle
    )

    assert response.status_code == 404

def test_delete_nonexistent_vehicle(client):
    response = client.delete("/vehicle/1HGCM82633A004352")

    assert response.status_code == 404

def test_malformed_json(client):
    response = client.post(
        "/vehicle",
        content='{"vin": "ABC"',
        headers={"Content-Type": "application/json"}
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Malformed JSON request"


def test_invalid_attributes(client, sample_vehicle):
    invalid = sample_vehicle.copy()
    invalid["vin"] = "ABC"
    invalid["horse_power"] = -100
    invalid["purchase_price"] = "-500.00"
    invalid["manufacturer_name"] = ""

    response = client.post("/vehicle", json=invalid)

    assert response.status_code == 422
    assert len(response.json()["detail"]) == 4


def test_missing_attributes(client):
    response = client.post("/vehicle", json={})

    assert response.status_code == 422
    assert len(response.json()["detail"]) == 8


def test_invalid_data_type(client, sample_vehicle):
    invalid = sample_vehicle.copy()
    invalid["horse_power"] = "hello"

    response = client.post("/vehicle", json=invalid)

    assert response.status_code == 422


def test_update_duplicate_vin(client, sample_vehicle):
    client.post("/vehicle", json=sample_vehicle)

    second = sample_vehicle.copy()
    second["vin"] = "1HGCM82633A004353"

    client.post("/vehicle", json=second)

    second["vin"] = sample_vehicle["vin"].lower()

    response = client.put(
        "/vehicle/1HGCM82633A004353",
        json=second
    )

    assert response.status_code == 422
    assert len(client.get("/vehicle").json()) == 2

    original = client.get("/vehicle/1HGCM82633A004353")
    assert original.status_code == 200


def test_update_persistence(client, sample_vehicle):
    client.post("/vehicle", json=sample_vehicle)

    vin = sample_vehicle["vin"]

    updated = sample_vehicle.copy()
    updated["description"] = "Updated description"

    response = client.put(f"/vehicle/{vin}", json=updated)
    assert response.status_code == 200

    response = client.get(f"/vehicle/{vin}")

    assert response.status_code == 200
    assert response.json()["description"] == "Updated description"


def test_case_insensitive_update(client, sample_vehicle):
    client.post("/vehicle", json=sample_vehicle)

    vin = sample_vehicle["vin"].lower()

    updated = sample_vehicle.copy()
    updated["horse_power"] = 300

    response = client.put(f"/vehicle/{vin}", json=updated)

    assert response.status_code == 200
    assert response.json()["horse_power"] == 300


def test_case_insensitive_delete(client, sample_vehicle):
    client.post("/vehicle", json=sample_vehicle)

    vin = sample_vehicle["vin"].lower()

    response = client.delete(f"/vehicle/{vin}")

    assert response.status_code == 204
    assert client.get("/vehicle").json() == []


def test_malformed_json_update(client, sample_vehicle):
    client.post("/vehicle", json=sample_vehicle)

    vin = sample_vehicle["vin"]

    response = client.put(
        f"/vehicle/{vin}",
        content='{"vin": "ABC"',
        headers={"Content-Type": "application/json"}
    )

    assert response.status_code == 400


def test_invalid_update(client, sample_vehicle):
    client.post("/vehicle", json=sample_vehicle)

    vin = sample_vehicle["vin"]

    invalid = sample_vehicle.copy()
    invalid["horse_power"] = -50

    response = client.put(f"/vehicle/{vin}", json=invalid)

    assert response.status_code == 422

    original = client.get(f"/vehicle/{vin}")
    assert original.json()["horse_power"] == 192

def test_deleted_id_not_reused(client, sample_vehicle):
    first = client.post("/vehicle", json=sample_vehicle)
    assert first.status_code == 201

    first_id = first.json()["id"]
    vin = sample_vehicle["vin"]

    assert client.delete(f"/vehicle/{vin}").status_code == 204

    second = client.post("/vehicle", json=sample_vehicle)
    assert second.status_code == 201

    assert second.json()["id"] != first_id