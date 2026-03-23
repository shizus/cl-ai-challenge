# Graph Database Design for Todoist Tasks

This document outlines the graph database schema for storing Todoist tasks in Neo4j.

## Core Entities and Relationships

The main entities in our Todoist graph are `Task`, `Project`, `Section`, and `Label`.

```mermaid
graph TD
    P(Project) -->|HAS_SECTION| S(Section)
    S -->|CONTAINS_TASK| T(Task)
    P -->|CONTAINS_TASK| T
    T -->|HAS_SUBTASK| T2(Task)
    T -->|HAS_LABEL| L(Label)
```

### Nodes

1.  **Task (`:Task`)**: Represents a single Todoist task.
    *   **Properties**: `id`, `content`, `description`, `priority`, `due_date`, `url`.

2.  **Project (`:Project`)**: Represents a Todoist project.
    *   **Properties**: `id`, `name`.

3.  **Section (`:Section`)**: Represents a section within a project.
    *   **Properties**: `id`, `name`.

4.  **Label (`:Label`)**: Represents a label that can be applied to tasks.
    *   **Properties**: `id`, `name`.

### Relationships

1.  **`[:HAS_SUBTASK]`**: A directed relationship from a parent `Task` to a child `Task`. This creates a clear hierarchy for nested tasks.
    *   `(parent:Task)-[:HAS_SUBTASK]->(child:Task)`

2.  **`[:CONTAINS_TASK]`**: A directed relationship from a `Project` or `Section` to a `Task`. This shows where a task belongs.
    *   `(project:Project)-[:CONTAINS_TASK]->(task:Task)`
    *   `(section:Section)-[:CONTAINS_TASK]->(task:Task)`

3.  **`[:HAS_SECTION]`**: A directed relationship from a `Project` to a `Section`.
    *   `(project:Project)-[:HAS_SECTION]->(section:Section)`

4.  **`[:HAS_LABEL]`**: A directed relationship from a `Task` to a `Label`. A task can have multiple outgoing `HAS_LABEL` relationships.
    *   `(task:Task)-[:HAS_LABEL]->(label:Label)`

## Rationale for this Model

This model was chosen for its clarity and efficiency.

*   **Clarity**: The relationships `HAS_SUBTASK`, `CONTAINS_TASK`, and `HAS_LABEL` are explicit and easy to understand, mirroring the structure of Todoist.
*   **Query Performance**: This model allows for efficient querying of common questions, such as:
    *   Finding all tasks in a project: `MATCH (:Project {name: 'Work'})-[:CONTAINS_TASK]->(t:Task) RETURN t`
    *   Finding all sub-tasks of a given task.
    *   Finding all tasks with a specific label.
*   **Extensibility**: It's easy to add new node types (like `Comment` or `Attachment`) and relationships without redesigning the existing schema.

## Discarded Approaches

### 1. Storing Everything on the Task Node

One alternative was to store all information as properties on the `Task` node itself, using arrays for things like labels and project/section names as simple string properties.

*   **Why it was discarded**:
    *   **Querying is harder**: Finding all tasks for a given label would require scanning all `Task` nodes and checking if the label exists in an array property, which is less efficient than traversing a relationship.
    *   **Data Duplication**: Project and label names would be duplicated across many task nodes.
    *   **Poor Entity Representation**: Projects and Labels are distinct entities in Todoist. Representing them as separate nodes is a more accurate model of the domain.

### 2. Generic Relationships

Another approach was to use more generic relationship types, like `[:RELATED_TO]` or `[:IS_CHILD_OF]`.

*   **Why it was discarded**:
    *   **Lack of Semantic Meaning**: Generic relationships make graph queries harder to read and understand. You lose the immediate context of *how* two nodes are related.
    *   **Complex Queries**: Queries would need to inspect properties on the relationship or on the connected nodes to understand the nature of the connection, making them more complex.
