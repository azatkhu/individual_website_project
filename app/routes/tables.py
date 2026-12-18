from fastapi import FastAPI, Request, Query, APIRouter
from fastapi.params import Form, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from sqlalchemy import select
from typing import List

from app.database import get_db
from app.dependencies import require_user, require_role
from app.models.sales_overview import SalesOverview
from app.models.customers import Customers
from app.models.users import Users
from app.services.search import build_hash_index, check_id, binary_search
from app.services.table import get_selected_columns_data
from app.templates import templates 


router = APIRouter()

hash_index = None
sorted_customers_cache = None
sorted_sales_cache = None 

def get_hash_index(db: Session):

    global hash_index
    if hash_index is None:
        keys = db.scalars(select(SalesOverview.transaction_id)).all()
        hash_index = build_hash_index(list(keys))

    return hash_index

def get_sorted_sales_amounts(db: Session):
    
    global sorted_sales_cache
    if sorted_sales_cache is None:
        stmt = (
            select(SalesOverview.total_amount, SalesOverview.transaction_id)
            .where(SalesOverview.total_amount.is_not(None))
            .order_by(SalesOverview.total_amount)
        )

        records = db.execute(stmt).all()
        amounts = [r[0] for r in records]
        tx_ids = [r[1] for r in records]
        sorted_sales_cache = (amounts, tx_ids)

    return sorted_sales_cache

@router.get("/")
def root_redirect(user: Users = Depends(require_user)):
    return RedirectResponse(url="/homepage", status_code=302)

@router.get("/homepage", response_class=HTMLResponse)
def read_root(request: Request, user: Users = Depends(require_user)):

    return templates.TemplateResponse(
        request=request,
        name = "homepage.html",
        context = {},
    )

@router.get("/selectcolumns", response_class=HTMLResponse)
def choose_columns(request: Request, user: Users = Depends(require_user)):

    columns = list(SalesOverview.__table__.columns.keys())

    return templates.TemplateResponse(
        request = request, 
        name = "show_dataframe.html",
        context = {
            "columns": columns,
        }
    )

@router.get("/table", response_class=HTMLResponse)
def show_table(
    request: Request, 
    cols: List[str] = Query(default = []),
    db: Session =  Depends(get_db),
    user: Users = Depends(require_user),
):

    valid_cols, rows, error = get_selected_columns_data(db = db, list_cols = cols)

    return templates.TemplateResponse(
        request = request,
        name = "table.html",
        context = {
            "columns": valid_cols,
            "rows": rows,
            "error": error,
        }
    )

@router.get("/search_by_id", response_class=HTMLResponse)
def search(
    request: Request, 
    transaction_id: str | None = None, 
    db: Session = Depends(get_db),
    user: Users = Depends(require_user)
):

    hash_index = get_hash_index(db)
    row = None
    error = None

    if transaction_id is not None:

        transaction_id = transaction_id.strip()
        error = check_id(transaction_id, hash_index)  

        if error is None:
            row_obj = db.get(SalesOverview, transaction_id)

            if row_obj:
                row = {
                    col: getattr(row_obj, col) for col in SalesOverview.__table__.columns.keys()
                }
    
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
    
@router.get("/total_amount", response_class=HTMLResponse)
def search_by_amount(
    request: Request,
    db: Session = Depends(get_db),
    user: Users = Depends(require_user),
    min_amount: int | float | None = None, 
):
    cols = ["transaction_id",
        "transaction_date",
        "product_name",
        "category_name",
        "store_city",
        "quantity",
        "unit_price",
        "total_amount",
    ]
    rows = None

    if min_amount is not None:
        amounts, tx_ids = get_sorted_sales_amounts(db)
        left_index = binary_search(amounts, min_amount)
        target_ids = tx_ids[left_index:left_index + 50]

        if target_ids:
            stmt = (
                select(SalesOverview)
                .where(SalesOverview.transaction_id.in_(target_ids))
                .order_by(SalesOverview.total_amount)
            )
            sales_objs = db.scalars(stmt).all()
            rows = [{col: getattr(s, col) for col in cols} for s in sales_objs]
        else:
            rows = []

    return templates.TemplateResponse(
        request=request,
        name="search_amount.html",
        context={
            "selected_amount": min_amount,
            "columns": cols,
            "rows": rows,
        },
    )

