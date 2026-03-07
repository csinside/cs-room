def test_signup_success(client, csrf_headers_and_cookies):
    headers, cookies = csrf_headers_and_cookies
    response = client.post(
        "/signup",
        json={"email": "newuser@cmu.ac.th", "password": "testpassword123"},
        headers=headers,
        cookies=cookies
    )
    assert response.status_code == 200
    assert "access_token" in response.json()

def test_signup_duplicate_email(client, csrf_headers_and_cookies):
    headers, cookies = csrf_headers_and_cookies
    client.post("/signup", json={"email": "dup@cmu.ac.th", "password": "testpassword123"}, headers=headers, cookies=cookies)
    response = client.post("/signup", json={"email": "dup@cmu.ac.th", "password": "differentpassword"}, headers=headers, cookies=cookies)
    
    assert response.status_code == 400
    assert response.json()["detail"] == "Email already exists"

def test_signin_success(client, csrf_headers_and_cookies):
    headers, cookies = csrf_headers_and_cookies
    client.post("/signup", json={"email": "login@cmu.ac.th", "password": "testpassword123"}, headers=headers, cookies=cookies)
    response = client.post("/signin", json={"email": "login@cmu.ac.th", "password": "testpassword123"}, headers=headers, cookies=cookies)
    
    assert response.status_code == 200
    assert "access_token" in response.json()
