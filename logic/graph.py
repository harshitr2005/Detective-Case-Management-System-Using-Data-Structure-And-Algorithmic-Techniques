class Graph:
    def __init__(self):
        self.adjacency_list = {}

    def add_person(self, name):
        if name not in self.adjacency_list:
            self.adjacency_list[name] = []

    def add_connection(self, person1, person2):
        self.add_person(person1)
        self.add_person(person2)
        if person2 not in self.adjacency_list[person1]:
            self.adjacency_list[person1].append(person2)
        if person1 not in self.adjacency_list[person2]:
            self.adjacency_list[person2].append(person1)

    def bfs(self, start, target, return_trace=False):
        if start not in self.adjacency_list:
            return (None, []) if return_trace else None
        visited = set()
        queue = [(start, [start])]
        visited.add(start)
        trace = [start]

        while queue:
            current, path = queue.pop(0)
            if current == target:
                return (path, trace) if return_trace else path
            for neighbor in self.adjacency_list[current]:
                if neighbor not in visited:
                    visited.add(neighbor)
                    trace.append(neighbor)
                    queue.append((neighbor, path + [neighbor]))

        return (None, trace) if return_trace else None

    def get_network(self):
        nodes = [{"id": name, "label": name} for name in self.adjacency_list.keys()]
        edges = []
        seen = set()
        for p1, neighbors in self.adjacency_list.items():
            for p2 in neighbors:
                pair = tuple(sorted([p1, p2]))
                if pair not in seen:
                    seen.add(pair)
                    edges.append({"from": pair[0], "to": pair[1]})
        return {"nodes": nodes, "edges": edges}
