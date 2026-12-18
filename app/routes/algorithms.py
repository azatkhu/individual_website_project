from fastapi import APIRouter, Request
from fastapi.params import Depends, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from sqlalchemy import select 

from app.database import get_db
from app.dependencies import require_user
from app.models.sales_overview import SalesOverview
from app.models.users import Users
from app.structures.bootstrap import analyze_bootstrap
from app.structures.graph import ProductGraph
from app.structures.isolation_forest import detect_sales_anomalies
from app.structures.min_hash_lsh import MinHashLSH
from app.structures.min_heap import get_top_k_sales
from app.structures.segment_tree import SegmentTree 
from app.templates import templates


router = APIRouter()

segment_tree_cache = None

def get_gross_profit_segment_tree(db: Session):

    global segment_tree_cache

    if segment_tree_cache is None:
        sql_request = (
            select(SalesOverview.transaction_id, SalesOverview.transaction_date, SalesOverview.gross_profit)
            .where(SalesOverview.gross_profit.is_not(None))
            .order_by(SalesOverview.transaction_date, SalesOverview.transaction_id)
        )

        rows = db.execute(sql_request).all()
        profits = [float(row[2]) for row in rows]
        meta = [{
            "id": row[0], 
            "date": str(row[1]), 
            "profit": float(row[2]),
        } for row in rows]

        segment_tree = SegmentTree(profits)
        segment_tree_cache = (segment_tree, meta)

    return segment_tree_cache

@router.get("/segment_tree", response_class=HTMLResponse)
def segment_tree_page(
    request: Request,
    db: Session = Depends(get_db),
    user: Users = Depends(require_user),
    left: int | None = None,
    right: int | None = None,
):

    segment_tree, meta = get_gross_profit_segment_tree(db)
    total_transactions_count = segment_tree.size
    total_profit_in_range = None
    error = None
    chart_data = {
        "labels": [], 
        "values": [],
    }

    if left is not None and right is not None:
        if left < 0 or right >= total_transactions_count or left > right: 
            error = f"Нужно ввести корректный диапазон индексов от 0 до {total_transactions_count - 1}"
        
        else:
            total_profit_in_range = segment_tree.query(left, right)
            total_profit_in_range = round(total_profit_in_range, 2)
            step = max(1, (right - left + 1) // 30)

            for i in range(left, right + 1, step):
                sale_date = meta[i]["date"]
                profit_value = round(segment_tree.a[i] ,2)
                chart_data["labels"].append(f"№{i} - ({sale_date})") # это х
                chart_data["values"].append(profit_value) # это у 

    return templates.TemplateResponse(
        request = request,
        name = "segment_tree.html",
        context = {
            "total_transactions_count": total_transactions_count,
            "left": left if left is not None else 0,
            "right": right if right is not None else min(100, total_transactions_count-1),
            "total_profit_in_range": total_profit_in_range,
            "error": error,
            "chart_data": chart_data,
        },
    )

@router.post("/segment_tree/update")
def segment_tree_update(
    pos: int  = Form(),
    new_profit: float = Form(),
    left: int = Form(0),
    right: int = Form(100),
    db: Session = Depends(get_db),
    user: Users = Depends(require_user), 
):

    segment_tree, meta = get_gross_profit_segment_tree(db)

    if 0 <= pos < segment_tree.size:
        segment_tree.update(pos, new_profit)
        meta[pos]["profit"] = new_profit

    return RedirectResponse(url=f"/segment_tree?left={left}&right={right}", status_code=303)

@router.get("/bootstrap", response_class=HTMLResponse)
def bootstrap_page(
    request: Request,
    user: Users = Depends(require_user),
    db: Session = Depends(get_db),
    category: str | None = None,
    repeats: int = 1000,
):

    categories_sql_request = (
        select(SalesOverview.category_name)
        .where(SalesOverview.category_name.is_not(None))
        .distinct()
        .order_by(SalesOverview.category_name)
    )

    categories = list(db.scalars(categories_sql_request).all())

    result = None
    error = None

    if category is not None:
        if repeats < 100 or repeats > 5000:
            error = "Количество повторений должно быть от 100 до 5000"
        else:
            stmt = select(SalesOverview.discount_amount).where(
                SalesOverview.category_name == category,
                SalesOverview.discount_amount.is_not(None),
            )
            values = [float(value) for value in db.scalars(stmt).all()]

            if values:
                result = analyze_bootstrap(values, repeats=repeats)
            else:
                error = "Нет данных по выбранной категории"

    return templates.TemplateResponse(
        request=request,
        name="bootstrap.html",
        context={
            "categories": categories,
            "selected_category": category,
            "repeats": repeats,
            "result": result,
            "error": error,
        },
    )
    
minhash_cache = None

def get_customer_minhash_data(db: Session):
    global minhash_cache
    if minhash_cache is None:
        stmt = (
            select(SalesOverview.customer_id, SalesOverview.product_name)
            .where(
                SalesOverview.customer_id.is_not(None),
                SalesOverview.product_name.is_not(None),
            )
            .limit(15000)
        )
        rows = db.execute(stmt).all()

        profiles: dict[str, set[str]] = {}
        for customer_id, product_name in rows:
            profiles.setdefault(customer_id, set()).add(product_name)

        # Оставляем покупателей минимум с 2 разными товарами
        profiles = {cid: items for cid, items in profiles.items() if len(items) >= 2}
        minhash_cache = profiles

    return minhash_cache

@router.get("/minhash", response_class=HTMLResponse)
def minhash_page(
    request: Request,
    customer_id: str | None = None,
    width: int = 4,
    db: Session = Depends(get_db),
    user: Users = Depends(require_user),
):
    profiles = get_customer_minhash_data(db)
    customer_ids = sorted(profiles.keys())[:300]

    selected_items = []
    similar_customers = []
    candidates_count = 0
    total_profiles = len(profiles)
    chart_data = {"labels": [], "values": []}
    error = None

    if width not in (2, 4, 8, 16):
        error = "Ширина полосы (width) должна быть 2, 4, 8 или 16"

    elif customer_id and customer_id in profiles:
        selected_items = sorted(profiles[customer_id])

        lsh = MinHashLSH(num_perm=128, width=width)

        for cid, items in profiles.items():
            lsh.add(cid, items)

        candidates = lsh.find_candidates(customer_id)
        candidates_count = len(candidates)

        scores = []

        for other_id in candidates:
            exact_j = MinHashLSH.jaccard(profiles[customer_id], profiles[other_id])
            if exact_j > 0:
                scores.append((exact_j, other_id))

        scores.sort(reverse=True)

        for exact_j, other_id in scores[:5]:
            percent = round(exact_j * 100, 1)
            common_items = sorted(profiles[customer_id] & profiles[other_id])
            similar_customers.append(
                {
                    "customer_id": other_id,
                    "similarity_percent": percent,
                    "common_items": ", ".join(common_items),
                }
            )

            chart_data["labels"].append(other_id)
            chart_data["values"].append(percent)

    return templates.TemplateResponse(
        request=request,
        name="minhash.html",
        context={
            "customer_ids": customer_ids,
            "selected_customer_id": customer_id,
            "width": width,
            "selected_items": selected_items,
            "similar_customers": similar_customers,
            "candidates_count": candidates_count,
            "total_profiles": total_profiles,
            "chart_data": chart_data,
            "error": error,
        },
    )

isolation_forest_cache = None

def get_sales_records_for_isolation_forest(db: Session):
    
    global isolation_forest_cache

    if isolation_forest_cache is None:
        sql_request = (
            select(
                SalesOverview.transaction_id,
                SalesOverview.transaction_date,
                SalesOverview.product_name,
                SalesOverview.quantity,
                SalesOverview.total_amount,
                SalesOverview.gross_profit, 
            )
            .where(
                SalesOverview.quantity.is_not(None),
                SalesOverview.total_amount.is_not(None),
                SalesOverview.gross_profit.is_not(None),
            )
            .limit(10000)
            )
        
        rows = db.execute(sql_request).all()
        isolation_forest_cache = [
            {
                "transaction_id": row[0],
                "transaction_date": row[1],
                "product_name": row[2],
                "quantity": row[3],
                "total_amount": row[4],
                "gross_profit": row[5],
            } for row in rows
        ]

    return isolation_forest_cache

@router.get("/isolation_forest", response_class = HTMLResponse)
def isolation_forest_page(
    request: Request,
    db: Session = Depends(get_db),
    user: Users = Depends(require_user),
    n_estimators: int = 100,
    contamination: float = 0.01,
):
    
    transactions = get_sales_records_for_isolation_forest(db)
    result = None
    error = None

    if n_estimators not in (25, 100, 200):
        error = "Число деревьев должно быть 25, 100 или 200"
    elif contamination not in (0.01, 0.02, 0.05):
        error = "Доля аномалий (contamination) должна быть 0.01, 0.02 или 0.05"
    elif transactions:
        result = detect_sales_anomalies(
            transactions,
            n_estimators=n_estimators,
            contamination=contamination,
        )

    return templates.TemplateResponse(
        request=request,
        name="isolation_forest.html",
        context={
            "n_estimators": n_estimators,
            "contamination": contamination,
            "result": result,
            "error": error,
        },
    )
    
allowed_rows = {
    "gross_profit": "Чистая прибыль (gross_profit)",
    "total_amount": "Сумма чека (total_amount)",
    "quantity": "Количество товаров (quantity)",
}

@router.get("/top_k_heap", response_class=HTMLResponse)
def top_k_heap_page(
    request: Request,
    db: Session = Depends(get_db),
    user: Users = Depends(require_user),
    metric: str = "gross_profit",
    k: int = 10,
):
    transactions = get_sales_records_for_isolation_forest(db)
    top_transactions = []
    chart_data = {"labels": [], "values": []}
    error = None

    if metric not in allowed_rows:
        error = "Некорректный столбец для сортировки"

    elif k < 1 or k > 50:
        error = "Количество элементов K должно быть от 1 до 50"

    elif transactions:
        top_transactions = get_top_k_sales(transactions, metric=metric, k=k)
        chart_data["labels"] = [transaction["transaction_id"] for transaction in top_transactions]
        chart_data["values"] = [round(float(transaction[metric]), 2) for transaction in top_transactions]

    return templates.TemplateResponse(
        request=request,
        name="heap.html",
        context={
            "metrics": allowed_rows,
            "selected_metric": metric,
            "k": k,
            "top_records": top_transactions,
            "chart_data": chart_data,
            "error": error,
        },
    )

@router.get("/pagerank")
def pagerank_page(
    request: Request,
    db: Session = Depends(get_db),
    user: Users = Depends(require_user),
    damping: float = 0.85,
):

    sql_request = (
        select(SalesOverview.basket_id, SalesOverview.product_name)
        .where(SalesOverview.basket_id.is_not(None), SalesOverview.product_name.is_not(None))
        .limit(10000)
    )

    baskets = {}
    rows = db.execute(sql_request).all()

    for basket_id, product_name in rows:
        baskets.setdefault(basket_id, set()).add(product_name)

    graph = ProductGraph(baskets)
    nodes_count = len(graph.connections)
    edges_count = sum(len(neighbor) for neighbor in graph.connections.values()) // 2
    top_products = graph.pagerank(damping=damping)[:10]

    return templates.TemplateResponse(
        request=request,
        name="pagerank.html",
        context={
            "damping": damping,
            "top_products": top_products,
            "nodes_count": nodes_count,
            "edges_count": edges_count,
        },
    ) 
