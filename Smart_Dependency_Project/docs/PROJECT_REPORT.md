# Project Report
## Smart Dependency and Project Execution Manager

### 1. Introduction
The Smart Dependency and Project Execution Manager is a Python desktop application that determines a valid order for executing tasks when some tasks depend on others. It models tasks as vertices and dependencies as directed edges in a graph.

### 2. Problem Statement
Develop a project dependency management system that schedules tasks based on their dependencies and execution order. Represent tasks as vertices and dependencies as directed edges. Implement Topological Sorting using BFS (Kahn's Algorithm) and DFS to determine a valid execution sequence. The system should also identify cycles in dependencies and analyse the performance of both approaches.

### 3. Objectives
- Represent project tasks and dependencies using a directed graph.
- Generate a valid task execution sequence using BFS/Kahn's algorithm.
- Generate a valid task execution sequence using DFS.
- Identify circular dependencies.
- Compare the measured execution times of both approaches.
- Provide a graphical interface for managing and viewing project dependencies.
- Save and load project data.

### 4. Tools and Technologies
Python, Tkinter, JSON, and Python standard-library modules (`collections`, `time`, `json`, `pathlib`).

### 5. Graph Representation
Each task is a vertex. A directed edge `u -> v` means task `u` must be completed before task `v`. The graph is stored as an adjacency list. A valid dependency graph without cycles is a Directed Acyclic Graph (DAG).

### 6. Algorithms
#### 6.1 BFS – Kahn's Algorithm
1. Calculate the indegree of every vertex.
2. Insert every zero-indegree vertex into a queue.
3. Remove a vertex from the queue and append it to the execution order.
4. Decrease the indegree of its outgoing neighbors.
5. Insert a neighbor when its indegree becomes zero.
6. If the output contains fewer vertices than the graph, a cycle exists.

#### 6.2 DFS Topological Sorting
1. Mark each vertex as unvisited.
2. Visit each unvisited vertex recursively.
3. Mark a vertex as active while exploring its neighbors.
4. An edge to an active vertex indicates a cycle.
5. After all neighbors are processed, append the vertex to a finishing stack.
6. Reverse the finishing stack to obtain the topological order.

#### 6.3 Cycle Detection
The DFS cycle detector uses three states: unvisited, active, and completed. Encountering an edge to an active vertex identifies a back edge and therefore a directed cycle. The application can display a cycle path.

### 7. Complexity Analysis
Let V be the number of vertices and E the number of edges.

| Algorithm | Time Complexity | Auxiliary Space |
|---|---|---|
| BFS / Kahn | O(V + E) | O(V) |
| DFS topological sort | O(V + E) | O(V) |
| DFS cycle detection | O(V + E) | O(V) |

The adjacency-list graph representation itself requires O(V + E) space.

### 8. Application Modules
- `core/graph.py`: graph representation, task/dependency operations, sorting, and cycle detection.
- `core/benchmark.py`: generates test graphs and measures BFS/DFS execution time.
- `core/storage.py`: JSON persistence.
- `ui/app.py`: Tkinter graphical user interface.
- `main.py`: application entry point.

### 9. Testing
Test with an acyclic graph and confirm both algorithms produce valid topological orders. Then introduce a cycle, such as A -> B -> C -> A, and confirm both algorithms reject the graph as cyclic. Also test task editing/deletion, save/load, and performance benchmarking.

### 10. Conclusion
The application demonstrates how graph algorithms can solve practical project scheduling problems. Topological sorting determines a valid execution sequence, while cycle detection identifies dependency conflicts that make scheduling impossible. Both BFS/Kahn and DFS run in O(V + E) time using an adjacency-list representation.

### 11. Future Scope
Possible extensions include task status tracking, due dates, project timelines, parallel task scheduling, user authentication, database storage, and exportable reports.
