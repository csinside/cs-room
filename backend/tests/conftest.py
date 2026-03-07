import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.db.database import Base, get_db
from app.authentication.users_handler import get_current_user
from app.db.models import User

# Use an in-memory SQLite database for blazing-fast, isolated tests
# (Or keep your Postgres CI URL if you prefer to test against real Postgres)
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="function")
def db_session():
    """Creates a fresh database for each test."""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)

@pytest.fixture(scope="function")
def client(db_session):
    """Overrides the get_db dependency to use the test database."""
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
            
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c

# --- CSRF Fixture ---
@pytest.fixture
def csrf_headers_and_cookies(client: TestClient):
    """Fetches a fresh CSRF token and cookie for testing state-changing routes."""
    response = client.get("/api/csrf-token")
    assert response.status_code == 200
    token = response.json()["csrf_token"]
    cookies = response.cookies.get_dict()
    headers = {"X-CSRF-Token": token}
    return headers, cookies

# --- Role-Based User Fixtures ---
@pytest.fixture
def mock_admin(client):
    admin_user = User(email="admin@cmu.ac.th", cmu_email="admin@cmu.ac.th", role="admin", hashed_password="pw")
    app.dependency_overrides[get_current_user] = lambda: admin_user
    yield admin_user
    app.dependency_overrides.pop(get_current_user, None)

@pytest.fixture
def mock_professor(client):
    prof_user = User(email="prof@cmu.ac.th", cmu_email="prof.p@cmu.ac.th", role="professor", hashed_password="pw")
    app.dependency_overrides[get_current_user] = lambda: prof_user
    yield prof_user
    app.dependency_overrides.pop(get_current_user, None)

@pytest.fixture
def mock_user(client):
    student_user = User(email="student@cmu.ac.th", cmu_email="student_s@cmu.ac.th", role="user", hashed_password="pw")
    app.dependency_overrides[get_current_user] = lambda: student_user
    yield student_user
    app.dependency_overrides.pop(get_current_user, None)
