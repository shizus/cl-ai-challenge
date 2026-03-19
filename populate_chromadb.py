import argparse
import json
import os
import uuid
from datetime import UTC, datetime, timedelta
from typing import Any
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import chromadb

TODOIST_COMPLETED_ENDPOINT = "https://api.todoist.com/sync/v9/completed/get_all"


def _iso_utc(dt: datetime) -> str:
    return dt.astimezone(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _http_get_json(url: str, token: str, params: dict[str, Any]) -> dict[str, Any]:
    query = urlencode(params)
    request = Request(
        f"{url}?{query}",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
        method="GET",
    )

    with urlopen(request) as response:
        data = response.read().decode("utf-8")

    return json.loads(data)


def fetch_completed_tasks_last_year(token: str, page_size: int = 200) -> list[dict[str, Any]]:
    now = datetime.now(UTC)
    since = now - timedelta(days=365)

    all_items: list[dict[str, Any]] = []
    offset = 0

    while True:
        payload = _http_get_json(
            TODOIST_COMPLETED_ENDPOINT,
            token,
            {
                "since": _iso_utc(since),
                "until": _iso_utc(now),
                "limit": page_size,
                "offset": offset,
            },
        )

        items = payload.get("items", [])
        if not isinstance(items, list):
            raise RuntimeError("Todoist API returned an unexpected payload: 'items' is not a list.")

        all_items.extend(items)

        if len(items) < page_size:
            break

        offset += len(items)

    return all_items


def build_document(task: dict[str, Any]) -> str:
    content = str(task.get("content", "")).strip()
    description = str(task.get("description", "")).strip()

    if description:
        return f"{content}\n\n{description}"

    return content


def task_id_for_chroma(task: dict[str, Any]) -> str:
    source_id = str(task.get("task_id") or task.get("id") or "")
    completed_at = str(task.get("completed_at") or "")

    if source_id and completed_at:
        return f"todoist:{source_id}:{completed_at}"

    if source_id:
        return f"todoist:{source_id}"

    return f"todoist:generated:{uuid.uuid4()}"


def task_metadata(task: dict[str, Any]) -> dict[str, Any]:
    return {
        "source": "todoist",
        "task_id": str(task.get("task_id") or task.get("id") or ""),
        "project_id": str(task.get("project_id") or ""),
        "section_id": str(task.get("section_id") or ""),
        "priority": int(task.get("priority") or 0),
        "completed_at": str(task.get("completed_at") or ""),
        "added_at": str(task.get("added_at") or ""),
        "checked": bool(task.get("checked") if task.get("checked") is not None else True),
    }


def save_tasks_to_chroma(tasks: list[dict[str, Any]], chroma_path: str, collection_name: str) -> int:
    client = chromadb.PersistentClient(path=chroma_path)
    collection = client.get_or_create_collection(name=collection_name)

    if not tasks:
        return 0

    ids: list[str] = []
    documents: list[str] = []
    metadatas: list[dict[str, Any]] = []

    for task in tasks:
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


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Fetch completed Todoist tasks from the last year and store them in ChromaDB."
    )
    parser.add_argument(
        "--todoist-token",
        default=os.getenv("TODOIST_API_TOKEN", ""),
        help="Todoist API token. Defaults to TODOIST_API_TOKEN env var.",
    )
    parser.add_argument(
        "--chroma-path",
        default=os.getenv("CHROMA_PATH", "./chroma_db"),
        help="Path to Chroma persistent directory. Defaults to CHROMA_PATH or ./chroma_db.",
    )
    parser.add_argument(
        "--collection",
        default=os.getenv("CHROMA_COLLECTION", "todoist_tasks"),
        help="Chroma collection name. Defaults to CHROMA_COLLECTION or todoist_tasks.",
    )
    parser.add_argument(
        "--page-size",
        type=int,
        default=200,
        help="Todoist pagination size. Defaults to 200.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    if not args.todoist_token:
        raise SystemExit(
            "Missing Todoist token. Set TODOIST_API_TOKEN or pass --todoist-token."
        )

    tasks = fetch_completed_tasks_last_year(args.todoist_token, page_size=args.page_size)
    saved_count = save_tasks_to_chroma(tasks, args.chroma_path, args.collection)

    print(f"Fetched {len(tasks)} completed tasks from Todoist.")
    print(f"Saved {saved_count} tasks into Chroma collection '{args.collection}'.")
    print(f"Chroma path: {args.chroma_path}")


if __name__ == "__main__":
    main()
