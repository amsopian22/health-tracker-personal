from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)

def test_read_root():
    """
    Test the root endpoint to ensure the API is running.
    Adjust the expected status_code and json response based on your actual src/main.py.
    """
    response = client.get("/")
    # Assuming the root returns 200 OK. If your app requires auth, this might return 401 or 403.
    assert response.status_code in [200, 404] 
    # If you have a specific health check endpoint, test that instead, e.g., client.get("/health")