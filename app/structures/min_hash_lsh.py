from collections import defaultdict 
from datasketch import MinHash


class MinHashLSH:

    def __init__(self, num_perm: int = 128, width: int = 4, seed: int = 42):
        """Инициализация

        Args:
            num_perm: длина цифрового оотпечатка одного покупателя (подписи).
            width: по сколько чисел режем подпись на кусочки или полосы.
            seed: начальное число для генерации случайных хэш-функций. 
        """
        
        self.num_perm = num_perm
        self.width = width
        self.seed = seed
        self.signatures: dict[str, tuple[int]] = {}
        self.buckets: dict[tuple, set[str]] = defaultdict(set)

    def compute_signatures(self, items: set[str]) -> tuple[int]:
        """Внутри MinHash есть 128 разных хэш-функций.
        
        Args:
            items: множество из строк, в моем случае там будут товары покупателя.
        
        Returns:
            tuple: кортеж из 128 мин чисел, тк update прогоняет каждое значение из списка в 128 хэш-функциях и возвращает для каждой функции мин знач.
        """

        min_hash = MinHash(num_perm=self.num_perm, seed=self.seed)

        for item in sorted(items):
            min_hash.update(str(item).encode("utf-8"))
        
        return tuple(int(x) for x in min_hash.hashvalues)

    def _bands_of(self, sig: tuple[int]) -> list[tuple[int]]:
        """Делим кортеж на равные части по width=4 элементов в каждой.
        
        Args:
            sig: подпись из 128 чисел по умолчанию.

        Returns: 
            list: список из 32 кортежей по width=4 элементов. 
        """

        return [tuple(sig[i : i + self.width])  for i in range(0, len(sig), self.width)]

    def add(self, user_id: str, items: set[str]):
        """Строится подпись из 128 чисел для пользователя и сохраняет в signatures.
        Затем подпись режется на 32 полосы по 4 числа и нумерует полосы (в цикле).
        """

        sig = self.compute_signatures(items)
        self.signatures[user_id] = sig

        for band_number, part in enumerate(self._bands_of(sig)):
            self.buckets[(band_number, part)].add(user_id)

    def find_candidates(self, user_id: str) -> set[str]:
        """Создание множества для сбора кандидатов. 
        Затем режем подпись покупателя на 32 полосы и для каждой полосы смотрим в self.buckets.
        С update перекидываем всех найденных в корзине людей в candidates.
        Удаляем самого пользователя оттуда.
        """

        if user_id not in self.signatures:
            return set()

        candidates = set()

        for band_number, part in enumerate(self._bands_of(self.signatures[user_id])):
            candidates.update(self.buckets.get((band_number, part), set()))
        
        candidates.discard(user_id)
        
        return candidates
        
    @staticmethod
    def jaccard(a: set[str], b: set[str]) -> float:
        return len(a & b) / len(a | b) if (a | b) else 1.0

