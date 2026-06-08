import sqlite3

from fastapi import APIRouter, HTTPException, Query, status

from app.database import connection
from app.schemas import Task, TaskCreate

router = APIRouter(prefix="/tasks", tags=["tasks"])


def _row_to_task(row: sqlite3.Row) -> Task:
    return Task(
        id=row["id"],
        title=row["title"],
        description=row["description"],
        completed=bool(row["completed"]),
        created_at=row["created_at"],
    )


def _fetch_task(conn: sqlite3.Connection, task_id: int) -> sqlite3.Row:
    row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return row


@router.get("", response_model=list[Task])
def list_tasks(completed: bool | None = Query(default=None)) -> list[Task]:
    with connection() as conn:
        if completed is None:
            rows = conn.execute("SELECT * FROM tasks ORDER BY id").fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM tasks WHERE completed = ? ORDER BY id",
                (1 if completed else 0,),
            ).fetchall()
    return [_row_to_task(r) for r in rows]


@router.post("", response_model=Task, status_code=status.HTTP_201_CREATED)
def create_task(payload: TaskCreate) -> Task:
    with connection() as conn:
        cur = conn.execute(
            "INSERT INTO tasks (title, description) VALUES (?, ?)",
            (payload.title, payload.description),
        )
        row = _fetch_task(conn, cur.lastrowid)
    return _row_to_task(row)


def _set_completed(task_id: int, value: bool) -> Task:
    with connection() as conn:
        _fetch_task(conn, task_id)
        conn.execute(
            "UPDATE tasks SET completed = ? WHERE id = ?",
            (1 if value else 0, task_id),
        )
        row = _fetch_task(conn, task_id)
    return _row_to_task(row)


@router.post("/{task_id}/complete", response_model=Task)
def complete_task(task_id: int) -> Task:
    return _set_completed(task_id, True)


@router.post("/{task_id}/incomplete", response_model=Task)
def incomplete_task(task_id: int) -> Task:
    return _set_completed(task_id, False)


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int) -> None:
    with connection() as conn:
        _fetch_task(conn, task_id)
        conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
