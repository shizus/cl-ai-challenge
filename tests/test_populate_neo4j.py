import pytest
from unittest.mock import patch, MagicMock
from cl_ai_challenge.populate_neo4j import run_populate_neo4j

@pytest.fixture
def mock_env(monkeypatch):
    monkeypatch.setenv("TODOIST_API_TOKEN", "fake-token")
    monkeypatch.setenv("NEO4J_URI", "bolt://localhost:7687")
    monkeypatch.setenv("NEO4J_USER", "neo4j")
    monkeypatch.setenv("NEO4J_PASSWORD", "password")

@patch('cl_ai_challenge.populate_neo4j.fetch_todoist_data')
@patch('cl_ai_challenge.populate_neo4j.Neo4jHandler')
def test_run_populate_neo4j(mock_neo4j_handler, mock_fetch_data, mock_env, capsys):
    mock_fetch_data.return_value = (
        [MagicMock(id='task1', parent_id=None)],  # tasks
        [MagicMock(id='proj1')],  # projects
        [MagicMock(id='sec1')],  # sections
        [MagicMock(id='lab1')]  # labels
    )
    mock_handler_instance = mock_neo4j_handler.return_value
    
    run_populate_neo4j()

    captured = capsys.readouterr()
    assert "Populating projects..." in captured.out
    assert "Populating sections..." in captured.out
    assert "Populating labels..." in captured.out
    assert "Populating tasks..." in captured.out
    assert "Neo4j database populated successfully!" in captured.out

    mock_fetch_data.assert_called_once_with("fake-token")
    mock_neo4j_handler.assert_called_once_with("bolt://localhost:7687", "neo4j", "password")
    
    mock_handler_instance.clear_database.assert_called_once()
    mock_handler_instance.create_constraints.assert_called_once()
    mock_handler_instance.add_project.assert_called_once()
    mock_handler_instance.add_section.assert_called_once()
    mock_handler_instance.add_label.assert_called_once()
    mock_handler_instance.add_task.assert_called_once()
    mock_handler_instance.close.assert_called_once()
