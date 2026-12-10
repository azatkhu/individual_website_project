import datetime 

from sqlalchemy import String, Integer, Float, Date, Time
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class SalesOverview(Base):
    __tablename__ = "v_sales_overview"

    transaction_id: Mapped[str] = mapped_column(String, primary_key=True)
    
    transaction_date: Mapped[datetime.date | None] = mapped_column(Date)
    transaction_time: Mapped[datetime.time | None] = mapped_column(Time)
    basket_id: Mapped[str | None] = mapped_column(String)

    customer_id: Mapped[str | None] = mapped_column(String)
    customer_gender: Mapped[str | None] = mapped_column(String)
    customer_age: Mapped[int | None] = mapped_column(Integer)
    customer_segment: Mapped[str | None] = mapped_column(String)
    membership_tier: Mapped[str | None] = mapped_column(String)

    store_id: Mapped[str | None] = mapped_column(String)
    store_type: Mapped[str | None] = mapped_column(String)
    store_city: Mapped[str | None] = mapped_column(String)
    store_region: Mapped[str | None] = mapped_column(String)

    product_id: Mapped[str | None] = mapped_column(String)
    product_name: Mapped[str | None] = mapped_column(String)
    subcategory_name: Mapped[str | None] = mapped_column(String)
    category_name: Mapped[str | None] = mapped_column(String)
    department_name: Mapped[str | None] = mapped_column(String)
    brand_name: Mapped[str | None] = mapped_column(String)

    quantity: Mapped[int | None] = mapped_column(Integer)
    unit_price: Mapped[float | None] = mapped_column(Float)
    discount_amount: Mapped[float | None] = mapped_column(Float)
    tax_amount: Mapped[float | None] = mapped_column(Float)
    net_sales: Mapped[float | None] = mapped_column(Float)
    total_amount: Mapped[float | None] = mapped_column(Float)
    cost_of_goods_sold: Mapped[float | None] = mapped_column(Float)
    gross_profit: Mapped[float | None] = mapped_column(Float)
    sales_channel: Mapped[str | None] = mapped_column(String)

    year: Mapped[int | None] = mapped_column(Integer)
    quarter: Mapped[int | None] = mapped_column(Integer)
    month: Mapped[int | None] = mapped_column(Integer)
    day_name: Mapped[str | None] = mapped_column(String)
    season: Mapped[str | None] = mapped_column(String)
    