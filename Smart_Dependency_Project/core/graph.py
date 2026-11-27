from collections import defaultdict, deque
from time import perf_counter

class DependencyGraph:
    """Directed graph: edge u -> v means u must finish before v can start."""

    def __init__(self):
        self.tasks = {}          # task_id -> task details
        self.adj = defaultdict(set)

    def add_task(self, task_id, name, description=""):
        task_id = str(task_id).strip()
        if not task_id:
            raise ValueError("Task ID cannot be empty.")
        if task_id in self.tasks:
            raise ValueError(f"Task ID '{task_id}' already exists.")
        self.tasks[task_id] = {"name": name.strip(), "description": description.strip()}
        self.adj[task_id]  # ensure key exists

    def update_task(self, task_id, name, description=""):
        if task_id not in self.tasks:
            raise ValueError("Task not found.")
        self.tasks[task_id] = {"name": name.strip(), "description": description.strip()}

    def delete_task(self, task_id):
        if task_id not in self.tasks:
            raise ValueError("Task not found.")
        del self.tasks[task_id]
        self.adj.pop(task_id, None)
        for neighbors in self.adj.values():
            neighbors.discard(task_id)

    def add_dependency(self, prerequisite, dependent):
        if prerequisite not in self.tasks or dependent not in self.tasks:
            raise ValueError("Both tasks must exist before adding a dependency.")
        if prerequisite == dependent:
            raise ValueError("A task cannot depend on itself.")
        if dependent in self.adj[prerequisite]:
            raise ValueError("This dependency already exists.")
        self.adj[prerequisite].add(dependent)

    def remove_dependency(self, prerequisite, dependent):
        self.adj[prerequisite].discard(dependent)

    def edges(self):
        return [(u, v) for u in self.tasks for v in sorted(self.adj[u])]

    def indegrees(self):
        degree = {task_id: 0 for task_id in self.tasks}
        for u in self.tasks:
            for v in self.adj[u]:
                degree[v] += 1
        return degree

    def kahn_topological_sort(self):
        """BFS / Kahn's algorithm. Returns order, cycle flag, elapsed seconds."""
        start = perf_counter()
        indegree = self.indegrees()
        queue = deque([t for t in self.tasks if indegree[t] == 0])
        order = []
        while queue:
            current = queue.popleft()
            order.append(current)
            for neighbor in sorted(self.adj[current]):
                indegree[neighbor] -= 1
                if indegree[neighbor] == 0:
                    queue.append(neighbor)
        elapsed = perf_counter() - start
        has_cycle = len(order) != len(self.tasks)
        return order if not has_cycle else [], has_cycle, elapsed

    def dfs_topological_sort(self):
        """DFS topological sort with three-color cycle detection."""
        start = perf_counter()
        WHITE, GRAY, BLACK = 0, 1, 2
        color = {t: WHITE for t in self.tasks}
        stack = []
        has_cycle = False

        def visit(node):
            nonlocal has_cycle
            color[node] = GRAY
            for neighbor in sorted(self.adj[node]):
                if color[neighbor] == GRAY:
                    has_cycle = True
                    return
                if color[neighbor] == WHITE:
                    visit(neighbor)
                    if has_cycle:
                        return
            color[node] = BLACK
            stack.append(node)

        for task_id in self.tasks:
            if color[task_id] == WHITE:
                visit(task_id)
                if has_cycle:
                    break

        elapsed = perf_counter() - start
        return (list(reversed(stack)) if not has_cycle else []), has_cycle, elapsed

    def find_cycle(self):
        """Return one cycle path, if present, using DFS recursion-stack tracking."""
        color = {t: 0 for t in self.tasks}
        parent = {}

        def visit(node):
            color[node] = 1
            for nxt in self.adj[node]:
                if color[nxt] == 0:
                    parent[nxt] = node
                    found = visit(nxt)
                    if found:
                        return found
                elif color[nxt] == 1:
                    path = [nxt]
                    cur = node
                    while cur != nxt and cur in parent:
                        path.append(cur)
                        cur = parent[cur]
                    path.append(nxt)
                    path.reverse()
                    return path
            color[node] = 2
            return None

        for t in self.tasks:
            if color[t] == 0:
                found = visit(t)
                if found:
                    return found
        return None

    def to_dict(self):
        return {"tasks": [{"id": k, **v} for k, v in self.tasks.items()],
                "dependencies": self.edges()}

    @classmethod
    def from_dict(cls, data):
        graph = cls()
        for task in data.get("tasks", []):
            graph.add_task(task["id"], task.get("name", ""), task.get("description", ""))
        for u, v in data.get("dependencies", []):
            if u in graph.tasks and v in graph.tasks:
                graph.add_dependency(u, v)
        return graph
