from fastapi import FastAPI, Request, Query, APIRouter
from fastapi.params import Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from typing import List

from app.auth import check_credentials, login_user, get_current_user, logout_user
from app.build_hash_index import build_hash_index
from app.get_dataframe import get_dataframe
from app.columns_count_validation import check_error_return_html_table
from app.check_id import check_id
from app.templates import templates 
from app.binary_search import sorted_df, binary_search


router = APIRouter()

path = "data/supermarket_large_dataset.csv"
df = get_dataframe(path)

size = df.shape

unique_field = "transaction_id"
series = df[unique_field]
keys = series.tolist()

hash_index = build_hash_index(keys)

@router.get("/")
def require_user(request: Request):

    user = get_current_user(request)

    if user is None:
        return RedirectResponse(url = "/login", status_code = 302)

    return user

@router.get("/homepage", response_class=HTMLResponse)
def read_root(request: Request):

    user = require_user(request)

    if isinstance(user, RedirectResponse):
        return user 

    return templates.TemplateResponse(
        request=request,
        name = "homepage.html",
        context = {},
    )

@router.get("/selectcolumns", response_class=HTMLResponse)
def choose_columns(request: Request):

    user = require_user(request)

    if isinstance(user, RedirectResponse):
        return user 

    return templates.TemplateResponse(
        request = request, 
        name = "show_dataframe.html",
        context = {
            "columns": df.columns.tolist(),
        }
    )

@router.get("/table", response_class=HTMLResponse)
def show_table(request: Request, cols: List[str] = Query(default = [])):

    user = require_user(request)

    if isinstance(user, RedirectResponse):
        return user 

    table_html, error = check_error_return_html_table(df = df, list_cols = cols)

    return templates.TemplateResponse(
        request = request,
        name = "table.html",
        context = {
            "selected_columns": cols,
            "error": error,
            "table": table_html,
        }
    )

@router.get("/search_by_id", response_class=HTMLResponse)
def search(request: Request, transaction_id: str = None):
    
    user = require_user(request)

    if isinstance(user, RedirectResponse):
        return user 

    row = None
    error = None
    #list_od_ids = None

    if transaction_id is not None:

        transaction_id = transaction_id.strip()
        error = check_id(transaction_id, keys)  

        if error is None:
            row_id = hash_index.get(transaction_id)
            row = df.iloc[row_id].to_dict()
    
    list_of_ids = hash_index.get_keys()[:1000]

    return templates.TemplateResponse(
        request = request,
        name = "search.html",
        context = {
            "selected_transaction_id": transaction_id,
            "selected_row": row,
            "error": error,
            "ids": list_of_ids,
        }
    )

@router.get("/customer_income", response_class=HTMLResponse)
def customer_income(request: Request, customer_income_user_input: int | float = None):
    
    user = require_user(request)
    
    if isinstance(user, RedirectResponse):
        return user 
        
    table_html = None 
        
    if customer_income_user_input is not None:
        left_index = binary_search(customer_income_user_input)
        result_df = sorted_df.iloc[left_index:]
        table_html = result_df.head(50).to_html(index = False)
    
    return templates.TemplateResponse(
        request = request,
        name = "customer_income.html",
        context = {
            "table": table_html,
        }
    )
        