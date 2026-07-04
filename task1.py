import sys
from collections import deque, defaultdict

# Налаштування кодування для виводу UTF-8 символів у консоль
try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

SOURCE = "S"
SINK = "T"
INF = 10 ** 9

TERMINALS = ["Термінал 1", "Термінал 2"]
WAREHOUSES = ["Склад 1", "Склад 2", "Склад 3", "Склад 4"]

# Ребра логістичної мережі: (звідки, куди, пропускна здатність)
TERMINAL_TO_WAREHOUSE = [
    ("Термінал 1", "Склад 1", 25),
    ("Термінал 1", "Склад 2", 20),
    ("Термінал 1", "Склад 3", 15),
    ("Термінал 2", "Склад 3", 15),
    ("Термінал 2", "Склад 4", 30),
    ("Термінал 2", "Склад 2", 10),
]
WAREHOUSE_TO_STORE = [
    ("Склад 1", "Магазин 1", 15),
    ("Склад 1", "Магазин 2", 10),
    ("Склад 1", "Магазин 3", 20),
    ("Склад 2", "Магазин 4", 15),
    ("Склад 2", "Магазин 5", 10),
    ("Склад 2", "Магазин 6", 25),
    ("Склад 3", "Магазин 7", 20),
    ("Склад 3", "Магазин 8", 15),
    ("Склад 3", "Магазин 9", 10),
    ("Склад 4", "Магазин 10", 20),
    ("Склад 4", "Магазин 11", 10),
    ("Склад 4", "Магазин 12", 15),
    ("Склад 4", "Магазин 13", 5),
    ("Склад 4", "Магазин 14", 10),
]


class MaxFlowGraph:
    def __init__(self):
        self.capacity = {}   # u -> {v -> пропускна здатність}

    def add_edge(self, u, v, cap):
        self.capacity.setdefault(u, {})
        self.capacity.setdefault(v, {})
        self.capacity[u][v] = self.capacity[u].get(v, 0) + cap
        self.capacity[v].setdefault(u, 0)  # зворотне (residual) ребро

    def edmonds_karp(self, source, sink):
        flow = defaultdict(lambda: defaultdict(int))
        max_flow = 0
        steps = []

        while True:
            # BFS шукає найкоротший збільшувальний шлях у залишковій мережі
            parent = {source: None}
            queue = deque([source])
            while queue:
                u = queue.popleft()
                for v in self.capacity[u]:
                    if v not in parent and self.capacity[u][v] - flow[u][v] > 0:
                        parent[v] = u
                        queue.append(v)
            if sink not in parent:
                break

            # вузьке місце вздовж знайденого шляху
            path_flow = INF
            path = [sink]
            v = sink
            while parent[v] is not None:
                u = parent[v]
                path_flow = min(path_flow, self.capacity[u][v] - flow[u][v])
                path.append(u)
                v = u
            path.reverse()

            v = sink
            while parent[v] is not None:
                u = parent[v]
                flow[u][v] += path_flow
                flow[v][u] -= path_flow
                v = u

            max_flow += path_flow
            steps.append((path, path_flow))

        return max_flow, flow, steps


def build_graph():
    graph = MaxFlowGraph()
    for terminal in TERMINALS:
        graph.add_edge(SOURCE, terminal, INF)      # суперджерело
    for u, v, cap in TERMINAL_TO_WAREHOUSE + WAREHOUSE_TO_STORE:
        graph.add_edge(u, v, cap)
    for _, store, _ in WAREHOUSE_TO_STORE:
        graph.add_edge(store, SINK, INF)            # суперстік
    return graph


def terminal_store_flows(flow):
    """Декомпозує знайдений потік на цілочисельні маршрути «термінал → склад → магазин»."""
    # залишаємо лише додатні потоки на прямих ребрах мережі
    direct_edges = ([(SOURCE, t) for t in TERMINALS]
                    + [(u, v) for u, v, _ in TERMINAL_TO_WAREHOUSE]
                    + [(u, v) for u, v, _ in WAREHOUSE_TO_STORE]
                    + [(s, SINK) for _, s, _ in WAREHOUSE_TO_STORE])
    residual = defaultdict(dict)
    for u, v in direct_edges:
        if flow[u][v] > 0:
            residual[u][v] = flow[u][v]

    def find_path():
        stack = [(SOURCE, [SOURCE])]
        visited = set()
        while stack:
            node, path = stack.pop()
            if node == SINK:
                return path
            if node in visited:
                continue
            visited.add(node)
            for nxt, remaining in residual[node].items():
                if remaining > 0:
                    stack.append((nxt, path + [nxt]))
        return None

    pair_flow = defaultdict(int)
    while True:
        path = find_path()
        if path is None:
            break
        bottleneck = min(residual[path[i]][path[i + 1]] for i in range(len(path) - 1))
        for i in range(len(path) - 1):
            residual[path[i]][path[i + 1]] -= bottleneck
        pair_flow[(path[1], path[-2])] += bottleneck  # (термінал, магазин)

    rows = [(terminal, store, value) for (terminal, store), value in pair_flow.items()]
    rows.sort(key=lambda r: (r[0], int(r[1].split()[1])))
    return rows


def fmt(value):
    return str(value)


if __name__ == "__main__":
    graph = build_graph()
    max_flow, flow, steps = graph.edmonds_karp(SOURCE, SINK)

    print(f"Максимальний потік у мережі: {max_flow} одиниць")
    print(f"Кількість збільшувальних шляхів (ітерацій Едмондса-Карпа): {len(steps)}\n")

    print("Покроковий розрахунок (знайдені шляхи та їхній потік):")
    for i, (path, path_flow) in enumerate(steps, 1):
        route = " → ".join(node for node in path if node not in (SOURCE, SINK))
        print(f"  Крок {i:2d}: {route}  (+{path_flow})")

    print("\nФактичний потік «термінал → магазин»:")
    print(f"{'Термінал':<12}{'Магазин':<12}{'Фактичний потік (одиниць)':>26}")
    rows = terminal_store_flows(flow)
    for terminal, store, value in rows:
        print(f"{terminal:<12}{store:<12}{fmt(value):>26}")
    print(f"\nСумарно доставлено: {fmt(sum(r[2] for r in rows))} одиниць")
