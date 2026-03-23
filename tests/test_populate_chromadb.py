import pytest
from unittest.mock import patch, MagicMock
from cl_ai_challenge.populate_chromadb import run_populate_chromadb

@pytest.fixture
def mock_env(monkeypatch):
    monkeypatch.setenv("TODOIST_API_TOKEN", "fake-token")
    monkeypatch.setenv("CHROMA_PATH", "./test_chroma_db")
    monkeypatch.setenv("CHROMA_COLLECTION", "test_collection")

@patch('cl_ai_challenge.populate_chromadb.fetch_completed_tasks_last_year')
@patch('cl_ai_challenge.populate_chromadb.save_tasks_to_chroma')
def test_run_populate_chromadb(mock_save_tasks, mock_fetch_tasks, mock_env, capsys):
    mock_fetch_tasks.return_value = [{'id': 1, 'content': 'Test Task'}]
    mock_save_tasks.return_value = 1

    run_populate_chromadb()

    captured = capsys.readouterr()
    assert "Fetched 1 completed tasks from Todoist." in captured.out
    assert "Saved 1 tasks into Chroma collection 'test_collection'." in captured.out
    assert "Chroma path: ./test_chroma_db" in captured.out

    mock_fetch_tasks.assert_called_once_with("fake-token", page_size=200)
    mock_save_tasks.assert_called_once_with([{'id': 1, 'content': 'Test Task'}], './test_chroma_db', 'test_collection')
