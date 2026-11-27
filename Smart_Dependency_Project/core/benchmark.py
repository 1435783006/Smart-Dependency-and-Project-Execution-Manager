from time import perf_counter
from .graph import DependencyGraph

def make_test_graph(size, pattern="chain"):
    """Create deterministic synthetic DAGs for algorithm benchmarking."""
    g = DependencyGraph()
    for i in range(size):
        g.add_task(str(i), f"Task {i}")
    if pattern == "chain":
        for i in range(size - 1):
            g.add_dependency(str(i), str(i + 1))
    elif pattern == "wide":
        for i in range(1, size):
            g.add_dependency("0", str(i))
    else:  # layered-ish sparse DAG
        for i in range(size):
            for j in range(i + 1, min(size, i + 4)):
                g.add_dependency(str(i), str(j))
    return g

def benchmark(sizes=(50, 100, 250, 500)):
    results = []
    for size in sizes:
        graph = make_test_graph(size, "sparse")
        _, cycle_bfs, bfs_time = graph.kahn_topological_sort()
        _, cycle_dfs, dfs_time = graph.dfs_topological_sort()
        results.append({
            "vertices": size,
            "edges": len(graph.edges()),
            "bfs_seconds": bfs_time,
            "dfs_seconds": dfs_time,
            "valid": not cycle_bfs and not cycle_dfs
        })
    return results
