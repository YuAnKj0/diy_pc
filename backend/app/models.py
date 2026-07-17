"""SQLAlchemy ORM 模型定义。"""
from datetime import datetime
from decimal import Decimal

from sqlalchemy import DECIMAL, DateTime, ForeignKey, Index, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Category(Base):
    """配件分类模型。"""

    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False, comment="分类名称")
    code: Mapped[str] = mapped_column(String(30), nullable=False, unique=True, comment="分类编码")
    icon: Mapped[str | None] = mapped_column(String(50), default=None, comment="图标")
    sort_order: Mapped[int] = mapped_column(Integer, default=0, comment="排序")
    description: Mapped[str | None] = mapped_column(String(200), default=None, comment="描述")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())

    components: Mapped[list["Component"]] = relationship(
        back_populates="category", cascade="all, delete-orphan"
    )


class Component(Base):
    """配件模型。"""

    __tablename__ = "components"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    category_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("categories.id", ondelete="RESTRICT"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False, comment="配件名称")
    brand: Mapped[str] = mapped_column(String(50), nullable=False, comment="品牌")
    model: Mapped[str | None] = mapped_column(String(100), default=None, comment="型号")
    price: Mapped[Decimal] = mapped_column(DECIMAL(10, 2), nullable=False, default=0, comment="价格(元)")
    power_watt: Mapped[int] = mapped_column(Integer, default=0, comment="功耗(W)")
    stock: Mapped[int] = mapped_column(Integer, default=0, comment="库存")
    socket: Mapped[str | None] = mapped_column(String(30), default=None, comment="接口类型")
    form_factor: Mapped[str | None] = mapped_column(String(30), default=None, comment="规格")
    image_url: Mapped[str | None] = mapped_column(String(255), default=None, comment="图片地址")
    description: Mapped[str | None] = mapped_column(Text, default=None, comment="详细描述")
    is_active: Mapped[int] = mapped_column(Integer, default=1, comment="是否上架")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=func.now(), onupdate=func.now()
    )

    category: Mapped["Category"] = relationship(back_populates="components")

    __table_args__ = (
        Index("idx_comp_category", "category_id"),
        Index("idx_comp_brand", "brand"),
    )


class Build(Base):
    """装机方案模型。"""

    __tablename__ = "builds"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False, comment="方案名称")
    description: Mapped[str | None] = mapped_column(Text, default=None, comment="方案描述")
    total_price: Mapped[Decimal] = mapped_column(DECIMAL(10, 2), default=0, comment="总价")
    total_power: Mapped[int] = mapped_column(Integer, default=0, comment="总功耗")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=func.now(), onupdate=func.now()
    )

    items: Mapped[list["BuildItem"]] = relationship(
        back_populates="build", cascade="all, delete-orphan"
    )


class BuildItem(Base):
    """方案配件关联模型。"""

    __tablename__ = "build_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    build_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("builds.id", ondelete="CASCADE"), nullable=False
    )
    component_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("components.id", ondelete="RESTRICT"), nullable=False
    )
    quantity: Mapped[int] = mapped_column(Integer, default=1, comment="数量")

    build: Mapped["Build"] = relationship(back_populates="items")
    component: Mapped["Component"] = relationship()

    __table_args__ = (Index("idx_bi_build", "build_id"),)
