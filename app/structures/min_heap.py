class MinHeap:
    
    def __init__(self):
        """Список из кортежей, в которых дробное число и словарь"""

        self.data = []

    def __len__(self) -> int:
        return len(self.data)

    def sift_up(self, idx: int) -> None:
        while idx > 0:
            parent = (idx - 1) // 2
            if self.data[idx][0] < self.data[parent][0]:
                self.data[idx], self.data[parent] = self.data[parent], self.data[idx]
                idx = parent
            else:
                break

    def sift_down(self, idx: int) -> None:
        n = len(self.data)
        while True:
            smallest = idx
            left = 2 * idx + 1
            right = 2 * idx + 2

            if left < n and self.data[left][0] < self.data[smallest][0]:
                smallest = left
            if right < n and self.data[right][0] < self.data[smallest][0]:
                smallest = right

            if smallest != idx:
                self.data[idx], self.data[smallest] = self.data[smallest], self.data[idx]
                idx = smallest
            else:
                break

    def push(self, key: float, item: dict) -> None:
        self.data.append((key, item))
        self.sift_up(len(self.data) - 1)

    def pop(self) -> tuple[float, dict] | None:
        if not self.data:
            return None
        if len(self.data) == 1:
            return self.data.pop()

        root = self.data[0]
        self.data[0] = self.data.pop()
        self.sift_down(0)
        return root

    def push_top_k(self, key: float, item: dict, k: int) -> None:
        if k <= 0:
            return
        if len(self.data) < k:
            self.push(key, item)
        elif key > self.data[0][0]:
            self.data[0] = (key, item)
            self.sift_down(0)


def get_top_k_sales(records: list[dict], metric: str = "gross_profit", k: int = 10) -> list[dict]:
    heap = MinHeap()

    for record in records:
        
        val = record.get(metric)
        if val is not None:
            heap.push_top_k(float(val), record, k)

    result = []

    while len(heap) > 0:
        _, item = heap.pop()
        result.append(item)

    result.reverse()

    return result
