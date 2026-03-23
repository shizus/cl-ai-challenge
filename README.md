# CL-AI Challenge

This project is a command-line interface (CLI) application designed to interact with the Todoist API. It allows you to fetch your tasks and store them in different types of databases, ChromaDB for vector search and Neo4j for graph-based analysis. It also includes a chatbot component.

## Features

- **Todoist Integration**: Fetches tasks, projects, sections, and labels from your Todoist account.
- **ChromaDB Population**: Stores completed Todoist tasks from the last year into a ChromaDB collection for semantic search and analysis.
- **Neo4j Population**: Creates a graph representation of your current Todoist tasks, projects, sections, and labels in a Neo4j database.
- **Chatbot**: A simple chatbot interface.
- **CLI**: A user-friendly command-line interface built with Typer for easy interaction.

## Project Structure

The project is organized as follows:

```
.
├── src
│   └── cl_ai_challenge
│       ├── __init__.py
│       ├── chat.py
│       ├── cli.py
│       ├── main.py
│       ├── populate_chromadb.py
│       └── populate_neo4j.py
├── tests
│   ├── test_cli.py
│   ├── test_populate_chromadb.py
│   └── test_populate_neo4j.py
├── .env.example
├── graph_db.md
├── poetry.lock
├── pyproject.toml
└── README.md
```

- `src/cl_ai_challenge`: Contains the main source code for the application.
- `tests`: Contains unit and integration tests for the project.
- `graph_db.md`: Documentation for the Neo4j graph schema.
- `pyproject.toml`: Defines project dependencies and metadata.

## Installation and Setup

1.  **Clone the repository:**
    ```bash
    git clone <repository-url>
    cd cl-ai-challenge
    ```

2.  **Create a virtual environment:**
    This project uses `uv` for package management.
    ```bash
    uv venv
    ```
    `uv` will automatically use this virtual environment for subsequent commands.

3.  **Install dependencies:**
    ```bash
    uv pip install -e .
    uv pip install pytest # For running tests
    ```

4.  **Set up environment variables:**
    Create a `.env` file in the root of the project by copying the `.env.example` file. Then, fill in the required values.

    ```env
    TODOIST_API_KEY="your_todoist_api_key"
    TODOIST_API_TOKEN="your_todoist_api_token"

    # Neo4j Configuration
    NEO4J_URI="bolt://localhost:7687"
    NEO4J_USER="neo4j"
    NEO4J_PASSWORD="your_neo4j_password"

    # ChromaDB Configuration
    CHROMA_PATH="./chroma_db"
    CHROMA_COLLECTION="todoist_tasks"
    ```

## Usage

This project provides a CLI for easy interaction.

### Populate ChromaDB

To fetch your completed Todoist tasks from the last year and save them to ChromaDB:

```bash
uv run cl-ai-challenge populate-chromadb
```

### Populate Neo4j

To populate the Neo4j database with your current Todoist data:

```bash
uv run cl-ai-challenge populate-neo4j
```

### Start the Chatbot

To start the interactive chatbot:

```bash
uv run cl-ai-challenge chat
```

## Running Tests

To run the test suite, use `pytest`:

```bash
pytest
```
