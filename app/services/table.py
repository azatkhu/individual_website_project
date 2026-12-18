from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.sales_overview import SalesOverview

    
def get_selected_columns_data(
    db: Session, 
    list_cols: list[str]
) -> tuple[list[str], list[dict], str | None]:

    if not list_cols:
        return [], [], "Выберите хотя бы 1 столбец"

    if len(list_cols) > 20:
        return [], [], "Выберите до 20 столбцов включительно"

    valid_cols = [col for col in list_cols if hasattr(SalesOverview, col)]
    selected_attrs = [getattr(SalesOverview, col) for col in valid_cols]

    stmt = select(*selected_attrs).limit(10)
    rows = [dict(r) for r in db.execute(stmt).mappings().all()]

    return valid_cols, rows, None 
