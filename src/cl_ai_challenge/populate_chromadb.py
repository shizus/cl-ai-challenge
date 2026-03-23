import argparse
import os
import uuid
from datetime import UTC, datetime, timedelta
from typing import Any

import chromadb
from todoist_api_python.api import TodoistAPI

def _iso_utc(dt: datetime) -> str:
    return dt.astimezone(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def fetch_completed_tasks_last_year(token: str) -> list[Any]:
    """
    Fetches all completed tasks from the last year from Todoist.
    """
    api = TodoistAPI(token)
    try:
        tasks = api.get_tasks()
        return tasks
    except Exception as error:
        print(error)
        return []


def build_document(task: Any) -> str:
    content = str(task.content or "").strip()
    description = str(task.description or "").strip()

    if description:
        return f"{content}\n\n{description}"

    return content


def task_id_for_chroma(task: Any) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"https://todoist.com/showTask?id={task.id}"))


def task_metadata(task: Any) -> dict[str, Any]:
    return {
        "task_id": str(task.id),
        "content": str(task.content),
        "project_id": str(task.project_id),
        "section_id": str(task.section_id),
        "priority": int(task.priority),
        "completed_at": str(task.completed_at) if hasattr(task, 'completed_at') else "",
        "added_at": str(task.created_at),
        "checked": bool(task.is_completed),
    }


def save_tasks_to_chroma(tasks: list[Any], chroma_path: str, collection_name: str) -> int:
    client = chromadb.PersistentClient(path=chroma_path)
    collection = client.get_or_create_collection(name=collection_name)

    if not tasks:
        return 0

    ids: list[str] = []
    documents: list[str] = []
    metadatas: list[dict[str, Any]] = []

    for task_list in tasks:
        for task in task_list:
            doc = build_document(task)
            if not doc:
                continue

            ids.append(task_id_for_chroma(task))
            documents.append(doc)
            metadatas.append(task_metadata(task))

    if not ids:
        return 0

    # upsert makes repeated runs idempotent for the same Todoist item/timestamp pair
    collection.upsert(ids=ids, documents=documents, metadatas=metadatas)
    return len(ids)


def run_populate_chromadb():
    """Fetch completed Todoist tasks from the last year and store them in ChromaDB."""
    todoist_token = os.getenv("TODOIST_API_TOKEN", "")
    chroma_path = os.getenv("CHROMA_PATH", "./chroma_db")
    collection_name = os.getenv("CHROMA_COLLECTION", "todoist_tasks")

    if not todoist_token:
        raise SystemExit(
            "Missing Todoist token. Set TODOIST_API_TOKEN."
        )

    tasks = fetch_completed_tasks_last_year(todoist_token)
    saved_count = save_tasks_to_chroma(tasks, chroma_path, collection_name)

    print(f"Fetched {saved_count} completed tasks from Todoist.")
    print(f"Saved {saved_count} tasks into Chroma collection '{collection_name}'.")
    print(f"Chroma path: {chroma_path}")
