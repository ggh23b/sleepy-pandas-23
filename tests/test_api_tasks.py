def test_list_tasks_returns_seeded_rows(client):
    r = client.get("/v1/tasks")
    assert r.status_code == 200
    tasks = r.json()
    assert len(tasks) == 5
    assert [t["title"] for t in tasks] == ["Task 1", "Task 2", "Task 3", "Task 4", "Task 5"]
    assert [t["completed"] for t in tasks] == [False, False, False, True, True]


def test_list_tasks_filter_completed_true(client):
    r = client.get("/v1/tasks", params={"completed": "true"})
    assert r.status_code == 200
    tasks = r.json()
    assert len(tasks) == 2
    assert all(t["completed"] for t in tasks)


def test_list_tasks_filter_completed_false(client):
    r = client.get("/v1/tasks", params={"completed": "false"})
    assert r.status_code == 200
    tasks = r.json()
    assert len(tasks) == 3
    assert not any(t["completed"] for t in tasks)


def test_list_tasks_shape(client):
    r = client.get("/v1/tasks")
    task = r.json()[0]
    assert set(task.keys()) == {"id", "title", "description", "completed", "created_at"}
