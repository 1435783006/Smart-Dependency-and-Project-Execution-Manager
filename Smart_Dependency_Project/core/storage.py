import json
from pathlib import Path
from .graph import DependencyGraph

def save_graph(graph, filepath):
    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(graph.to_dict(), indent=4), encoding="utf-8")

def load_graph(filepath):
    data = json.loads(Path(filepath).read_text(encoding="utf-8"))
    return DependencyGraph.from_dict(data)
