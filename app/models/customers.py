from sqlalchemy import String, Integer, Float
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Customers(Base):
    __tablename__ = "customers"

    customer_id: Mapped[str] = mapped_column(String, primary_key = True)
    customer_age: Mapped[int | None] = mapped_column(Integer)
    customer_gender: Mapped[str | None] = mapped_column(String)
    customer_marital_status: Mapped[str | None] = mapped_column(String)
    customer_education: Mapped[str | None] = mapped_column(String)
    customer_occupation: Mapped[str | None] = mapped_column(String)
    customer_income: Mapped[float | None] = mapped_column(Float)
    household_size: Mapped[int | None] = mapped_column(Integer)
    number_of_children: Mapped[int | None] = mapped_column(Integer)
    customer_segment: Mapped[str | None] = mapped_column(String)
    customer_region: Mapped[str | None] = mapped_column(String)
    customer_city: Mapped[str | None] = mapped_column(String)
    customer_area_type: Mapped[str | None] = mapped_column(String)
    customer_membership_status: Mapped[str | None] = mapped_column(String)
    membership_tier: Mapped[str | None] = mapped_column(String)
    customer_since_year: Mapped[int | None] = mapped_column(Integer)
    customer_tenure_months: Mapped[int | None] = mapped_column(Integer)
    loyalty_program_member: Mapped[str | None] = mapped_column(String)
