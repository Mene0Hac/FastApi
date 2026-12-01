from copy import deepcopy

import pytest
from fastapi.testclient import TestClient

import database
from main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_database():
    database.tasks_db[:] = deepcopy(database.INITIAL_TASKS)
    yield
    database.tasks_db[:] = deepcopy(database.INITIAL_TASKS)


def test_root_and_api_v1_routes():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["version"] == "3.0.0"
    assert response.json()["api_prefix"] == "/api/v1"
    assert client.get("/api/v1/tasks").status_code == 200


def test_get_all_tasks_returns_four_tasks():
    response = client.get("/api/v1/tasks")
    assert response.status_code == 200
    assert response.json()["count"] == 4
    assert len(response.json()["tasks"]) == 4


@pytest.mark.parametrize("quadrant", ["Q1", "Q2", "Q3", "Q4"])
def test_filter_by_valid_quadrant(quadrant):
    response = client.get(f"/api/v1/tasks/quadrant/{quadrant}")
    assert response.status_code == 200
    assert response.json()["quadrant"] == quadrant
    assert all(item["quadrant"] == quadrant for item in response.json()["tasks"])


def test_filter_by_invalid_quadrant():
    response = client.get("/api/v1/tasks/quadrant/Q9")
    assert response.status_code == 400


def test_filter_by_status_and_invalid_status():
    completed = client.get("/api/v1/tasks/status/completed")
    pending = client.get("/api/v1/tasks/status/pending")
    invalid = client.get("/api/v1/tasks/status/unknown")
    assert completed.status_code == 200
    assert pending.status_code == 200
    assert completed.json()["count"] == 1
    assert pending.json()["count"] == 3
    assert invalid.status_code == 404


def test_search_and_query_validation():
    assert client.get("/api/v1/tasks/search", params={"q": "проект"}).status_code == 200
    assert client.get("/api/v1/tasks/search", params={"q": "x"}).status_code == 422
    assert client.get("/api/v1/tasks/search").status_code == 422


def test_get_task_and_missing_task():
    assert client.get("/api/v1/tasks/1").status_code == 200
    assert client.get("/api/v1/tasks/99999").status_code == 404


def test_create_task_with_optional_description():
    payload = {
        "title": "Подготовить презентацию",
        "is_important": True,
        "is_urgent": False,
    }
    response = client.post("/api/v1/tasks", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 5
    assert data["description"] == ""
    assert data["quadrant"] == "Q2"
    assert data["completed"] is False
    assert data["completed_at"] is None
    assert data["created_at"] is not None


@pytest.mark.parametrize(
    "payload",
    [
        {"description": "Название отсутствует", "is_important": True, "is_urgent": False},
        {"title": "", "is_important": True, "is_urgent": False},
        {"title": "Я", "is_important": True, "is_urgent": False},
        {"title": "А" * 101, "is_important": True, "is_urgent": False},
        {"title": "Неверный тип", "is_important": "yes", "is_urgent": False},
        {"title": "Нет срочности", "is_important": True},
        {"title": "Лишнее поле", "is_important": True, "is_urgent": False, "wrong": 1},
    ],
)
def test_create_task_rejects_invalid_data(payload):
    response = client.post("/api/v1/tasks", json=payload)
    assert response.status_code == 422


def test_update_task_recalculates_quadrant():
    response = client.put(
        "/api/v1/tasks/4",
        json={"is_important": True, "is_urgent": True, "title": "Новое название"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Новое название"
    assert data["quadrant"] == "Q1"


def test_update_missing_task_and_empty_update():
    assert client.put("/api/v1/tasks/99999", json={"title": "Новое имя"}).status_code == 404
    assert client.put("/api/v1/tasks/1", json={}).status_code == 422


def test_update_rejects_invalid_type():
    response = client.put("/api/v1/tasks/1", json={"is_urgent": "false"})
    assert response.status_code == 422


def test_complete_task_sets_timestamp():
    response = client.patch("/api/v1/tasks/2/complete")
    assert response.status_code == 200
    assert response.json()["completed"] is True
    assert response.json()["completed_at"] is not None
    assert client.patch("/api/v1/tasks/99999/complete").status_code == 404


def test_delete_task_and_missing_task():
    response = client.delete("/api/v1/tasks/4")
    assert response.status_code == 204
    assert response.content == b""
    assert client.delete("/api/v1/tasks/99999").status_code == 404
    assert client.get("/api/v1/tasks/4").status_code == 404


def test_stats_are_calculated_from_shared_database():
    response = client.get("/api/v1/stats")
    assert response.status_code == 200
    data = response.json()
    assert data["total_tasks"] == 4
    assert sum(data["by_quadrant"].values()) == 4
    assert data["by_status"] == {"completed": 1, "pending": 3}

    client.delete("/api/v1/tasks/3")
    updated = client.get("/api/v1/stats").json()
    assert updated["total_tasks"] == 3
    assert updated["by_status"]["completed"] == 0
