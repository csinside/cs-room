from app.main import app
from app.authentication.users_handler import get_current_user

def test_request_preview_success(client, mock_admin, mock_user, csrf_headers_and_cookies):
    headers, cookies = csrf_headers_and_cookies
    
    # 1. Setup: Explicitly act as an admin to create the room
    app.dependency_overrides[get_current_user] = lambda: mock_admin
    
    room_response = client.post(
        "/admin/add_room", 
        json={"room_name": "STUDY-01", "capacity": 10, "type": "Meeting", "description": ""},
        headers=headers, 
        cookies=cookies
    )
    assert room_response.status_code == 200 

    # 2. Act: Explicitly swap to a regular user to preview the reservation
    app.dependency_overrides[get_current_user] = lambda: mock_user
    
    form_data = {
        "title": "Study Group",
        "propose": "Midterm Prep",
        "room_name": "STUDY-01",
        "date": "2026-10-15",
        "start_time": "10:00:00",
        "end_time": "12:00:00",
        "to_professor": "prof.p@cmu.ac.th",
        "frequency" : "daily",
        "every" : 1
    }
    
    response = client.post(
        "/reservation/request_preview", 
        json=form_data, 
        headers=headers, 
        cookies=cookies
    )
    
    # 3. Assert
    assert response.status_code == 200
    data = response.json()
    assert data["is_valid"] is True
    assert data["succeeded_requests"]["room_name"] == "STUDY-01"
    
    # Clean up the override
    app.dependency_overrides.clear()
