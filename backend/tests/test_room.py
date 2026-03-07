def test_get_all_rooms_empty(client):
    response = client.get("/room")
    assert response.status_code == 200
    assert response.json() == []

def test_get_rooms_with_filters(client, mock_admin, csrf_headers_and_cookies):
    headers, cookies = csrf_headers_and_cookies
    
    # Setup: Create some rooms as admin
    client.post("/admin/add_room", json={"room_name": "LAB-A", "capacity": 20, "type": "Laboratory", "description": ""}, headers=headers, cookies=cookies)
    client.post("/admin/add_room", json={"room_name": "MEET-B", "capacity": 5, "type": "Meeting", "description": ""}, headers=headers, cookies=cookies)
    
    # Act: Filter as a normal user/guest (GET doesn't need CSRF)
    response = client.get("/room?room_type=meeting&capacity=4")
    
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["room_name"] == "MEET-B"
