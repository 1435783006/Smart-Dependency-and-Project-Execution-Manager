# Smart Dependency and Project Execution Manager

A Python desktop application that manages project tasks and their directed dependencies. It implements topological sorting using BFS (Kahn's Algorithm) and DFS, detects cycles, visualizes the dependency graph, saves/loads projects, and benchmarks both algorithms.

## Requirements
- Python 3.10 or newer recommended
- Tkinter (usually bundled with Python)
- No third-party packages are required

## Run
Open a terminal in this folder and run:

```bash
python main.py
```

On Windows, if `python` does not work, try:

```bash
py main.py
```

## Features
- Add, edit, and delete tasks
- Add directed dependencies (prerequisite -> dependent)
- BFS topological sorting using Kahn's algorithm
- DFS topological sorting with recursion-stack cycle detection
- Separate cycle-path detection
- Dependency graph visualization
- JSON save/load
- BFS vs DFS timing benchmark on generated DAGs

## Dependency meaning
An edge `A -> B` means task A must be completed before task B can begin.

## Complexity
For both topological sorting algorithms:
- Time: O(V + E)
- Auxiliary space: O(V) (the graph storage itself uses O(V + E))
- V = number of tasks; E = number of dependencies

## Important testing
1. Run BFS and DFS on the demo graph. Both should produce valid topological orders.
2. Add a dependency that creates a cycle, for example F -> A.
3. Run cycle detection. It should report a cycle.
4. Run BFS and DFS again. Both should report that no valid topological order exists.
5. Remove the cycle by loading the demo again.
6. Save a project and reopen it to test persistence.

## Project structure
```text
Smart_Dependency_Project/
├── main.py
├── core/
│   ├── graph.py
│   ├── benchmark.py
│   └── storage.py
├── ui/
│   └── app.py
├── data/
├── docs/
├── requirements.txt
└── README.md
```

## Notes
The benchmark reports actual runtime measured on the current computer. Results can vary across machines and repeated runs. The theoretical time complexity of BFS/Kahn and DFS topological sorting is O(V + E).
