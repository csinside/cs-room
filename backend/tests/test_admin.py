def test_add_room_as_admin(client, mock_admin):
    room_data = {
        "room_name": "LAB-101",
        "capacity": 30,
        "type": "Laboratory",
        "description": "Main Lab"
    }
    response = client.post("/admin/add_room", json=room_data)
    
    assert response.status_code == 200
    assert response.json()["status"] == "Success"

def test_add_room_duplicate(client, mock_admin):
    room_data = {"room_name": "LAB-101", "capacity": 30, "type": "Laboratory", "description": "Main Lab"}
    client.post("/admin/add_room", json=room_data)
    
    # Try adding the exact same room name
    response = client.post("/admin/add_room", json=room_data)
    assert response.status_code == 409
    assert "already exists" in response.json()["detail"]

def test_add_room_unauthorized(client, mock_user):
    room_data = {"room_name": "LAB-101", "capacity": 30, "type": "Laboratory", "description": "Main Lab"}
    
    # mock_user is a regular student, this should fail
    response = client.post("/admin/add_room", json=room_data)
    assert response.status_code == 403
    assert "Admin only" in response.json()["detail"]
