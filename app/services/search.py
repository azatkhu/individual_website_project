from app.services.dataframe import get_dataframe
from app.structures.hash_table import MyHashMap


df = get_dataframe()
sorted_df = df.dropna(subset = ["customer_income"]).sort_values("customer_income")
sorted_customer_income = sorted_df["customer_income"].tolist()

def binary_search(target):
    
    left = 0
    right = len(sorted_customer_income)
    
    while left < right:
        middle = (left + right) // 2
        
        if target > sorted_customer_income[middle]:
            left = middle + 1
        else:
            right = middle
            
    answer = left
    
    return answer

def build_hash_index(values):
    
    index = MyHashMap()

    for row_id, key in enumerate(values):
        index.put(key, row_id)

    return index

def check_id(transaction_id, hash_index):
    
    if not transaction_id or transaction_id.strip() == "":
            
            return "Введите id"
            
    if hash_index.get(transaction_id.strip()) is None: 
            
        return "Неправильный id"

    return None
