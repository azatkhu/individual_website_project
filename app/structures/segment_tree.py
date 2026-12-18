class SegmentTree:
    
    def __init__(self, a):

        self.size = len(a)
        self.a = a.copy()
        self.tree = [0] * (4 * self.size)

        if self.size > 0:
            self._build(1, 0, self.size - 1)

    def _build(self, v, tl, tr):

        if tl == tr:
            self.tree[v] = self.a[tl]

            return

        mid = (tl + tr) // 2

        self._build(2 * v, tl, mid)
        self._build(2 * v + 1, mid + 1, tr)
        self.tree[v] = self.tree[2 * v] + self.tree[2 * v + 1]

    def query(self, l, r):

        if l <= r and r < self.size and l >= 0:
            return self._query(1, 0, self.size - 1, l, r)

        return 0

    def _query(self, v, tl, tr, l, r):

        if l > tr or r < tl:
            return 0

        elif l <= tl and r >= tr:
            return self.tree[v]

        else:
            mid = (tl + tr) // 2

            sum_l = self._query(v * 2, tl, mid, l, r)
            sum_r = self._query(v * 2 + 1, mid + 1, tr, l, r)

            return sum_l + sum_r


    def update(self, pos, value):

        if 0 <= pos < self.size:
            if self.a[pos] != value:
                self.a[pos] = value
                self._update(1, 0, self.size - 1, pos, value)

    def _update(self, v, tl, tr, pos, value):

        if tl == tr:
            self.tree[v] = value

            return

        mid = (tl + tr) // 2

        if pos <= mid:
            self._update(v * 2, tl, mid, pos, value)

        else:
            self._update(v * 2 + 1, mid + 1, tr, pos, value)

        self.tree[v] = self.tree[v * 2] + self.tree[v * 2 + 1]
