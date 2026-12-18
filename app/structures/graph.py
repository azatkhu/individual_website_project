from collections import defaultdict


class ProductGraph:

    def __init__(self, baskets: dict[str, set[str]]) -> None:

        self.connections = defaultdict(set)
        
        for items in baskets.values():
            items_list = list(items)

            for i in range(len(items_list)):
                for j in range(i + 1, len(items_list)):

                    self.connections[items_list[i]].add(items_list[j])
                    self.connections[items_list[j]].add(items_list[i])

    def pagerank(self, damping: float = 0.85, iterations: int = 20) -> list[tuple[str, float, int]]:

        nodes = list(self.connections.keys())
        n = len(nodes)

        if n == 0:

            return []

        ranks = {node: 1.0 / n for node in nodes}

        for i in range(iterations):
            ranks = {node: (1.0 - damping) / n + damping * sum(ranks[neighbor] / len(self.connections[neighbor]) for neighbor in self.connections[node]) for node in nodes}

        ranked = [(node, round(score * 100, 3), len(self.connections[node])) for node, score in ranks.items()]
        ranked.sort(key=lambda x: x[1], reverse=True)

        return ranked
