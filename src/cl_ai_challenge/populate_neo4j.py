import os
from todoist_api_python.api import TodoistAPI
from neo4j import GraphDatabase
from dotenv import load_dotenv

load_dotenv()

# --- Environment Variables ---
TODOIST_API_TOKEN = os.getenv("TODOIST_API_TOKEN")
NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD")

class Neo4jHandler:
    def __init__(self, uri, user, password):
        self._driver = GraphDatabase.driver(uri, auth=(user, password))

    def close(self):
        self._driver.close()

    def _execute_write(self, query, **params):
        with self._driver.session() as session:
            return session.execute_write(self._run_query, query, **params)

    @staticmethod
    def _run_query(tx, query, **params):
        result = tx.run(query, **params)
        return [record for record in result]

    def clear_database(self):
        print("Clearing the Neo4j database...")
        query = "MATCH (n) DETACH DELETE n"
        self._execute_write(query)
        print("Database cleared.")

    def create_constraints(self):
        print("Creating constraints...")
        queries = [
            "CREATE CONSTRAINT IF NOT EXISTS FOR (t:Task) REQUIRE t.id IS UNIQUE",
            "CREATE CONSTRAINT IF NOT EXISTS FOR (p:Project) REQUIRE p.id IS UNIQUE",
            "CREATE CONSTRAINT IF NOT EXISTS FOR (s:Section) REQUIRE s.id IS UNIQUE",
            "CREATE CONSTRAINT IF NOT EXISTS FOR (l:Label) REQUIRE l.id IS UNIQUE",
        ]
        for query in queries:
            self._execute_write(query)
        print("Constraints created.")

    def add_project(self, project):
        query = "MERGE (p:Project {id: $id}) SET p.name = $name"
        self._execute_write(query, id=project.id, name=project.name)

    def add_section(self, section):
        query = """
        MERGE (s:Section {id: $id})
        SET s.name = $name
        WITH s
        MATCH (p:Project {id: $project_id})
        MERGE (p)-[:HAS_SECTION]->(s)
        """
        self._execute_write(query, id=section.id, name=section.name, project_id=section.project_id)

    def add_label(self, label):
        query = "MERGE (l:Label {id: $id}) SET l.name = $name"
        self._execute_write(query, id=label.id, name=label.name)

    def add_task(self, task):
        query = """
        MERGE (t:Task {id: $id})
        SET t.content = $content,
            t.description = $description,
            t.priority = $priority,
            t.due_date = $due_date,
            t.url = $url

        WITH t
        MATCH (p:Project {id: $project_id})
        MERGE (p)-[:CONTAINS_TASK]->(t)

        WITH t
        OPTIONAL MATCH (s:Section {id: $section_id})
        FOREACH (ignore IN CASE WHEN s IS NOT NULL THEN [1] ELSE [] END |
            MERGE (s)-[:CONTAINS_TASK]->(t)
        )

        WITH t
        OPTIONAL MATCH (parent:Task {id: $parent_id})
        FOREACH (ignore IN CASE WHEN parent IS NOT NULL THEN [1] ELSE [] END |
            MERGE (parent)-[:HAS_SUBTASK]->(t)
        )

        WITH t
        UNWIND $label_ids AS label_name
        MATCH (l:Label {name: label_name})
        MERGE (t)-[:HAS_LABEL]->(l)
        """
        self._execute_write(
            query,
            id=task.id,
            content=task.content,
            description=task.description,
            priority=task.priority,
            due_date=str(task.due.date) if task.due else None,
            url=task.url,
            project_id=task.project_id,
            section_id=task.section_id,
            parent_id=task.parent_id,
            label_ids=[l for l in task.labels]
        )


def fetch_todoist_data(api_token):
    """Fetches all tasks, projects, sections, and labels from Todoist."""
    api = TodoistAPI(api_token)
    try:
        print("Fetching data from Todoist...")
        tasks = api.get_tasks()
        projects = api.get_projects()
        sections = api.get_sections()
        labels = api.get_labels()
        print("Data fetched successfully.")
        return tasks, projects, sections, labels
    except Exception as error:
        print(f"Error fetching Todoist data: {error}")
        return None, None, None, None

def populate_neo4j(neo4j_handler, tasks_iterator, projects_iterator, sections_iterator, labels_iterator):
    """Populates the Neo4j database with Todoist data."""
    if not all((tasks_iterator, projects_iterator, sections_iterator, labels_iterator)):
        print("Aborting population due to missing data.")
        return

    neo4j_handler.clear_database()
    neo4j_handler.create_constraints()

    print("Populating projects...")
    for projects in projects_iterator:
        for project in projects:
            neo4j_handler.add_project(project)

    print("Populating sections...")
    for sections in sections_iterator:
        for section in sections:
            neo4j_handler.add_section(section)

    print("Populating labels...")
    for labels in labels_iterator:
        for label in labels:
            neo4j_handler.add_label(label)

    print("Populating tasks...")
    # Collect all tasks from the iterator into a single list
    all_tasks = [task for tasks in tasks_iterator for task in tasks]
    
    # Sort tasks to ensure parent tasks are created before sub-tasks
    all_tasks.sort(key=lambda x: x.parent_id if x.parent_id else "")
    for task in all_tasks:
        neo4j_handler.add_task(task)

    print("Neo4j database populated successfully!")


def run_populate_neo4j():
    """Main function to run the script."""
    if not all([TODOIST_API_TOKEN, NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD]):
        print("Error: Missing one or more required environment variables.")
        print("Please set TODOIST_API_TOKEN, NEO4J_URI, NEO4J_USER, and NEO4J_PASSWORD.")
        return

    tasks, projects, sections, labels = fetch_todoist_data(TODOIST_API_TOKEN)

    if tasks:
        neo4j_handler = Neo4jHandler(NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD)
        populate_neo4j(neo4j_handler, tasks, projects, sections, labels)
        neo4j_handler.close()
