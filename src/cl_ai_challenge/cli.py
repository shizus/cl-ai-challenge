from .chat import run_chat
from .populate_chromadb import run_populate_chromadb
from .populate_neo4j import run_populate_neo4j
import typer

app = typer.Typer()

@app.command()
def populate_neo4j():
    """
    Populates the Neo4j database with Todoist tasks.
    """
    print("Populating Neo4j...")
    run_populate_neo4j()

@app.command()
def populate_chromadb():
    """
    Populates the ChromaDB database.
    """
    print("Populating ChromaDB...")
    run_populate_chromadb()

@app.command()
def chat():
    """
    Starts the chat bot.
    """
    print("Starting chat bot...")
    run_chat()

if __name__ == "__main__":
    app()
