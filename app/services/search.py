from app.structures.hash_table import MyHashMap


def binary_search(sorted_incomes: list[float], target: float) -> int:
    
    left = 0
    right = len(sorted_incomes)
    
    while left < right:
        middle = (left + right) // 2
        
        if target > sorted_incomes[middle]:
            left = middle + 1
        else:
            right = middle
            
    answer = left
    
    return answer

def build_hash_index(values: list[str]) -> MyHashMap:
    
    index = MyHashMap()

    for row_id, key in enumerate(values):
        index.put(key, row_id)

    return index

def check_id(transaction_id: str | None, hash_index: MyHashMap) -> str | None:
    
    if not transaction_id or transaction_id.strip() == "":
            
            return "Введите id"
            
    if hash_index.get(transaction_id.strip()) is None: 
            
        return "Неправильный id"

    return None
