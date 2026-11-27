import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from core.graph import DependencyGraph
from core.storage import save_graph, load_graph
from core.benchmark import benchmark

class DependencyManagerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Smart Dependency & Project Execution Manager")
        self.root.geometry("1120x760")
        self.root.minsize(900, 620)
        self.graph = DependencyGraph()
        self._style()
        self._build()
        self.load_demo()

    def _style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Title.TLabel", font=("Segoe UI", 19, "bold"))
        style.configure("Sub.TLabel", font=("Segoe UI", 10))
        style.configure("Treeview", rowheight=27, font=("Segoe UI", 10))
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))
        style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"))

    def _build(self):
        header = ttk.Frame(self.root, padding=(18, 14))
        header.pack(fill="x")
        ttk.Label(header, text="Smart Dependency Manager", style="Title.TLabel").pack(anchor="w")
        ttk.Label(header, text="Plan tasks, manage dependencies, detect cycles and compare graph algorithms.",
                  style="Sub.TLabel").pack(anchor="w", pady=(3, 0))

        toolbar = ttk.Frame(self.root, padding=(18, 0, 18, 10))
        toolbar.pack(fill="x")
        for label, command in [
            ("Add Task", self.add_task_dialog), ("Add Dependency", self.add_dependency_dialog),
            ("Remove Selected Task", self.delete_task), ("Save", self.save_project),
            ("Open", self.open_project), ("Load Demo", self.load_demo)
        ]:
            ttk.Button(toolbar, text=label, command=command).pack(side="left", padx=(0, 7))

        body = ttk.Panedwindow(self.root, orient="horizontal")
        body.pack(fill="both", expand=True, padx=18, pady=6)
        left = ttk.Frame(body, padding=8)
        right = ttk.Frame(body, padding=8)
        body.add(left, weight=3)
        body.add(right, weight=2)

        ttk.Label(left, text="Project Tasks", font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(0, 7))
        cols = ("id", "name", "description")
        self.tree = ttk.Treeview(left, columns=cols, show="headings", selectmode="browse")
        for col, title, width in [("id", "Task ID", 90), ("name", "Task Name", 190), ("description", "Description", 260)]:
            self.tree.heading(col, text=title)
            self.tree.column(col, width=width, anchor="w")
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<Double-1>", lambda e: self.edit_task_dialog())

        ttk.Label(left, text="Dependencies (prerequisite → dependent)", font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(15, 5))
        self.edge_list = tk.Listbox(left, height=7, font=("Consolas", 10))
        self.edge_list.pack(fill="x")

        ttk.Label(right, text="Execution Analysis", font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(0, 7))
        ttk.Button(right, text="Run BFS – Kahn's Algorithm", command=self.run_bfs, style="Accent.TButton").pack(fill="x", pady=3)
        ttk.Button(right, text="Run DFS Topological Sort", command=self.run_dfs, style="Accent.TButton").pack(fill="x", pady=3)
        ttk.Button(right, text="Detect Cycles", command=self.detect_cycles).pack(fill="x", pady=3)
        ttk.Button(right, text="Compare Performance", command=self.run_benchmark).pack(fill="x", pady=3)
        ttk.Button(right, text="Show Dependency Graph", command=self.show_graph).pack(fill="x", pady=3)

        self.result = tk.Text(right, height=17, wrap="word", font=("Consolas", 10), state="disabled")
        self.result.pack(fill="both", expand=True, pady=(12, 0))
        self.status = ttk.Label(self.root, text="Ready", relief="sunken", anchor="w", padding=5)
        self.status.pack(fill="x", side="bottom")

    def _write(self, text):
        self.result.configure(state="normal")
        self.result.delete("1.0", "end")
        self.result.insert("end", text)
        self.result.configure(state="disabled")

    def refresh(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for tid, details in self.graph.tasks.items():
            self.tree.insert("", "end", iid=tid, values=(tid, details["name"], details["description"]))
        self.edge_list.delete(0, "end")
        for u, v in self.graph.edges():
            self.edge_list.insert("end", f'{u} ({self.graph.tasks[u]["name"]})  ->  {v} ({self.graph.tasks[v]["name"]})')
        self.status.config(text=f'{len(self.graph.tasks)} tasks | {len(self.graph.edges())} dependencies')

    def add_task_dialog(self):
        self._task_form("Add Task")

    def edit_task_dialog(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Select task", "Select a task first.")
            return
        tid = selected[0]
        self._task_form("Edit Task", tid)

    def _task_form(self, title, task_id=None):
        win = tk.Toplevel(self.root)
        win.title(title)
        win.resizable(False, False)
        win.transient(self.root)
        win.grab_set()
        frame = ttk.Frame(win, padding=16)
        frame.pack(fill="both", expand=True)
        values = self.graph.tasks.get(task_id, {})
        ttk.Label(frame, text="Task ID").grid(row=0, column=0, sticky="w", pady=5)
        id_var = tk.StringVar(value=task_id or "")
        id_entry = ttk.Entry(frame, textvariable=id_var, width=34)
        id_entry.grid(row=0, column=1, pady=5)
        if task_id:
            id_entry.configure(state="disabled")
        ttk.Label(frame, text="Task name").grid(row=1, column=0, sticky="w", pady=5)
        name_var = tk.StringVar(value=values.get("name", ""))
        ttk.Entry(frame, textvariable=name_var, width=34).grid(row=1, column=1, pady=5)
        ttk.Label(frame, text="Description").grid(row=2, column=0, sticky="w", pady=5)
        desc_var = tk.StringVar(value=values.get("description", ""))
        ttk.Entry(frame, textvariable=desc_var, width=34).grid(row=2, column=1, pady=5)

        def save():
            try:
                if task_id:
                    self.graph.update_task(task_id, name_var.get(), desc_var.get())
                else:
                    self.graph.add_task(id_var.get(), name_var.get(), desc_var.get())
                self.refresh()
                win.destroy()
            except Exception as exc:
                messagebox.showerror("Unable to save task", str(exc), parent=win)
        ttk.Button(frame, text="Save Task", command=save).grid(row=3, column=0, columnspan=2, pady=12)

    def add_dependency_dialog(self):
        ids = list(self.graph.tasks)
        if len(ids) < 2:
            messagebox.showinfo("Add tasks first", "Create at least two tasks before adding a dependency.")
            return
        win = tk.Toplevel(self.root)
        win.title("Add Dependency")
        win.transient(self.root)
        win.grab_set()
        frame = ttk.Frame(win, padding=16)
        frame.pack()
        ttk.Label(frame, text="Prerequisite task (must happen first)").grid(row=0, column=0, sticky="w", pady=5)
        source = tk.StringVar(value=ids[0])
        ttk.Combobox(frame, textvariable=source, values=ids, state="readonly", width=28).grid(row=0, column=1, pady=5)
        ttk.Label(frame, text="Dependent task (happens after)").grid(row=1, column=0, sticky="w", pady=5)
        target = tk.StringVar(value=ids[1])
        ttk.Combobox(frame, textvariable=target, values=ids, state="readonly", width=28).grid(row=1, column=1, pady=5)
        def save():
            try:
                self.graph.add_dependency(source.get(), target.get())
                self.refresh()
                win.destroy()
            except Exception as exc:
                messagebox.showerror("Unable to add dependency", str(exc), parent=win)
        ttk.Button(frame, text="Add Dependency", command=save).grid(row=2, column=0, columnspan=2, pady=12)

    def delete_task(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Select task", "Select a task to remove.")
            return
        tid = selected[0]
        if messagebox.askyesno("Confirm", f"Delete task '{tid}' and its connected dependencies?"):
            self.graph.delete_task(tid)
            self.refresh()

    def run_bfs(self):
        order, cycle, elapsed = self.graph.kahn_topological_sort()
        if cycle:
            self._write("BFS / KAHN'S ALGORITHM\n\nCycle detected!\nNo valid execution order exists.\nUse Detect Cycles for more information.")
        else:
            names = [f'{tid} - {self.graph.tasks[tid]["name"]}' for tid in order]
            self._write("BFS / KAHN'S ALGORITHM\n\nValid execution sequence:\n\n" +
                        "\n".join(f"{i+1}. {name}" for i, name in enumerate(names)) +
                        f"\n\nExecution time: {elapsed:.8f} seconds\nComplexity: O(V + E)")
        self.status.config(text="BFS analysis completed")

    def run_dfs(self):
        order, cycle, elapsed = self.graph.dfs_topological_sort()
        if cycle:
            self._write("DFS TOPOLOGICAL SORT\n\nCycle detected!\nNo valid execution order exists.")
        else:
            names = [f'{tid} - {self.graph.tasks[tid]["name"]}' for tid in order]
            self._write("DFS TOPOLOGICAL SORT\n\nValid execution sequence:\n\n" +
                        "\n".join(f"{i+1}. {name}" for i, name in enumerate(names)) +
                        f"\n\nExecution time: {elapsed:.8f} seconds\nComplexity: O(V + E)")
        self.status.config(text="DFS analysis completed")

    def detect_cycles(self):
        cycle = self.graph.find_cycle()
        if cycle:
            labels = [f'{x} ({self.graph.tasks[x]["name"]})' for x in cycle]
            self._write("CYCLE DETECTION\n\nCircular dependency found:\n" + " -> ".join(labels) +
                        "\n\nThis cycle prevents a valid topological execution order.")
        else:
            self._write("CYCLE DETECTION\n\nNo cycle found.\nThe dependency graph is a DAG (Directed Acyclic Graph).")
        self.status.config(text="Cycle detection completed")

    def run_benchmark(self):
        results = benchmark()
        lines = ["PERFORMANCE COMPARISON", "", "Synthetic sparse DAG benchmark",
                 "Times are machine-dependent; run more than once for a fair comparison.", "",
                 f'{"Vertices":<12} {"Edges":<10} {"BFS (s)":<16} {"DFS (s)":<16}']
        for r in results:
            lines.append(f'{r["vertices"]:<12} {r["edges"]:<10} {r["bfs_seconds"]:<16.8f} {r["dfs_seconds"]:<16.8f}')
        lines += ["", "Both algorithms have O(V + E) time complexity.",
                  "Small timing differences are affected by hardware and runtime overhead."]
        self._write("\n".join(lines))
        self.status.config(text="Performance benchmark completed")

    def show_graph(self):
        win = tk.Toplevel(self.root)
        win.title("Dependency Graph")
        win.geometry("850x560")
        canvas = tk.Canvas(win, bg="#f4f7fb", highlightthickness=0)
        canvas.pack(fill="both", expand=True)
        tasks = list(self.graph.tasks)
        if not tasks:
            canvas.create_text(400, 250, text="No tasks to display", font=("Segoe UI", 16))
            return
        width = 850
        positions = {}
        # Simple layered layout based on longest predecessor distance for DAGs.
        order, cycle, _ = self.graph.kahn_topological_sort()
        if cycle:
            order = tasks
        level = {t: 0 for t in tasks}
        if not cycle:
            for u in order:
                for v in self.graph.adj[u]:
                    level[v] = max(level[v], level[u] + 1)
        layers = {}
        for t in tasks:
            layers.setdefault(level[t], []).append(t)
        max_level = max(layers) if layers else 0
        for lev, members in layers.items():
            x = 90 + lev * (650 / max(1, max_level))
            for idx, t in enumerate(members):
                y = 75 + idx * (400 / max(1, len(members)))
                positions[t] = (x, y)
        # Draw arrows first.
        for u, v in self.graph.edges():
            x1, y1 = positions[u]; x2, y2 = positions[v]
            canvas.create_line(x1+55, y1, x2-55, y2, arrow=tk.LAST, width=2, fill="#64748b")
        for tid, (x, y) in positions.items():
            canvas.create_oval(x-55, y-25, x+55, y+25, fill="#dbeafe", outline="#2563eb", width=2)
            canvas.create_text(x, y, text=f'{tid}: {self.graph.tasks[tid]["name"][:14]}',
                               font=("Segoe UI", 9, "bold"), fill="#172554")

    def save_project(self):
        path = filedialog.asksaveasfilename(defaultextension=".json",
                 filetypes=[("JSON project", "*.json")], initialdir="data")
        if path:
            try:
                save_graph(self.graph, path)
                self.status.config(text=f"Saved: {path}")
                messagebox.showinfo("Saved", "Project saved successfully.")
            except Exception as exc:
                messagebox.showerror("Save error", str(exc))

    def open_project(self):
        path = filedialog.askopenfilename(filetypes=[("JSON project", "*.json")], initialdir="data")
        if path:
            try:
                self.graph = load_graph(path)
                self.refresh()
                self._write(f"Loaded project: {path}")
            except Exception as exc:
                messagebox.showerror("Open error", str(exc))

    def load_demo(self):
        self.graph = DependencyGraph()
        demo_tasks = [
            ("A", "Requirement Analysis", "Gather project requirements"),
            ("B", "UI Design", "Prepare interface design"),
            ("C", "Backend Development", "Build application logic"),
            ("D", "Frontend Development", "Build user interface"),
            ("E", "Testing", "Test integrated application"),
            ("F", "Deployment", "Prepare final release")
        ]
        for item in demo_tasks:
            self.graph.add_task(*item)
        for u, v in [("A","B"), ("A","C"), ("B","D"), ("C","E"), ("D","E"), ("E","F")]:
            self.graph.add_dependency(u, v)
        self.refresh()
        self._write("Welcome!\n\nA sample project has been loaded.\n\n"
                    "Try BFS, DFS, Cycle Detection, Performance Comparison and Show Dependency Graph.")

def main():
    root = tk.Tk()
    DependencyManagerApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
