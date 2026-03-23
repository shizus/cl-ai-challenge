from typer.testing import CliRunner
from cl_ai_challenge.cli import app

runner = CliRunner()

def test_populate_neo4j():
    result = runner.invoke(app, ["populate-neo4j"])
    assert result.exit_code == 0
    assert "Populating Neo4j..." in result.stdout

def test_populate_chromadb():
    result = runner.invoke(app, ["populate-chromadb"])
    assert result.exit_code == 0
    assert "Populating ChromaDB..." in result.stdout

def test_chat():
    result = runner.invoke(app, ["chat"])
    assert result.exit_code == 0
    assert "Starting chat bot..." in result.stdout
