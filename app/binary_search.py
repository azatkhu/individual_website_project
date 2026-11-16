from app.get_dataframe import get_dataframe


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
