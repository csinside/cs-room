def test_signup_success(client):
    response = client.post(
        "/signup",
        json={"email": "newuser@cmu.ac.th", "password": "testpassword123"}
    )
    assert response.status_code == 200
    assert "access_token" in response.json()

def test_signup_duplicate_email(client):
    client.post("/signup", json={"email": "dup@cmu.ac.th", "password": "testpassword123"})
    response = client.post("/signup", json={"email": "dup@cmu.ac.th", "password": "differentpassword"})
    
    assert response.status_code == 400
    assert response.json()["detail"] == "Email already exists"

def test_signin_success(client):
    client.post("/signup", json={"email": "login@cmu.ac.th", "password": "testpassword123"})
    response = client.post("/signin", json={"email": "login@cmu.ac.th", "password": "testpassword123"})
    
    assert response.status_code == 200
    assert "access_token" in response.json()
