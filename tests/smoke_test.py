import requests

BASE = "http://localhost:8000"

def main():
    r = requests.get(f"{BASE}/health", timeout=10)
    r.raise_for_status()
    assert r.json().get("status") == "healthy"

    payload = {"query": "I am hiring for Java developers who can also collaborate effectively with my business teams."}
    r = requests.post(f"{BASE}/recommend", json=payload, timeout=30)
    r.raise_for_status()
    data = r.json()
    assert "recommended_assessments" in data
    assert 1 <= len(data["recommended_assessments"]) <= 10
    for item in data["recommended_assessments"]:
        for key in ["url","name","adaptive_support","description","duration","remote_support","test_type"]:
            assert key in item

    print("Smoke test passed.")

if __name__ == "__main__":
    main()
