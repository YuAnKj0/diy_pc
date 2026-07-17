"""CRUD 数据访问层，封装所有数据库操作。"""
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models import Build, BuildItem, Category, Component
from app.schemas import (
    BuildCreate,
    BuildUpdate,
    CategoryCreate,
    ComponentCreate,
    ComponentUpdate,
)


# ============================================================
# 分类 CRUD
# ============================================================
def get_categories(db: Session) -> list[Category]:
    """获取所有分类，按 sort_order 排序。"""
    stmt = select(Category).order_by(Category.sort_order, Category.id)
    return list(db.execute(stmt).scalars().all())


def get_category(db: Session, category_id: int) -> Category | None:
    """根据 ID 获取分类。"""
    return db.get(Category, category_id)


def get_category_by_code(db: Session, code: str) -> Category | None:
    """根据编码获取分类。"""
    stmt = select(Category).where(Category.code == code)
    return db.execute(stmt).scalar_one_or_none()


def create_category(db: Session, data: CategoryCreate) -> Category:
    """创建分类。"""
    category = Category(**data.model_dump())
    db.add(category)
    db.commit()
    db.refresh(category)
    return category


def delete_category(db: Session, category_id: int) -> bool:
    """删除分类，有关联配件时数据库会阻止删除。"""
    category = db.get(Category, category_id)
    if category is None:
        return False
    db.delete(category)
    db.commit()
    return True


# ============================================================
# 配件 CRUD
# ============================================================
def get_components(
    db: Session,
    category_id: int | None = None,
    brand: str | None = None,
    keyword: str | None = None,
    skip: int = 0,
    limit: int = 100,
) -> list[Component]:
    """查询配件列表，支持按分类、品牌、关键词过滤。"""
    stmt = select(Component).options(
        selectinload(Component.category)
    )
    if category_id is not None:
        stmt = stmt.where(Component.category_id == category_id)
    if brand is not None:
        stmt = stmt.where(Component.brand == brand)
    if keyword is not None:
        like = f"%{keyword}%"
        stmt = stmt.where(Component.name.like(like) | Component.brand.like(like))
    stmt = stmt.order_by(Component.id.desc()).offset(skip).limit(limit)
    return list(db.execute(stmt).scalars().all())


def get_component(db: Session, component_id: int) -> Component | None:
    """根据 ID 获取配件。"""
    stmt = (
        select(Component)
        .options(selectinload(Component.category))
        .where(Component.id == component_id)
    )
    return db.execute(stmt).scalar_one_or_none()


def create_component(db: Session, data: ComponentCreate) -> Component:
    """创建配件。"""
    component = Component(**data.model_dump())
    db.add(component)
    db.commit()
    db.refresh(component)
    return component


def update_component(
    db: Session, component_id: int, data: ComponentUpdate
) -> Component | None:
    """更新配件，仅更新非 None 字段。"""
    component = db.get(Component, component_id)
    if component is None:
        return None
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(component, field, value)
    db.commit()
    db.refresh(component)
    return component


def delete_component(db: Session, component_id: int) -> bool:
    """删除配件。"""
    component = db.get(Component, component_id)
    if component is None:
        return False
    db.delete(component)
    db.commit()
    return True


def get_distinct_brands(db: Session) -> list[str]:
    """获取所有配件品牌（去重）。"""
    stmt = select(Component.brand).distinct().order_by(Component.brand)
    return list(db.execute(stmt).scalars().all())


# ============================================================
# 装机方案 CRUD
# ============================================================
def get_builds(db: Session) -> list[Build]:
    """获取所有装机方案。"""
    stmt = (
        select(Build)
        .options(selectinload(Build.items).selectinload(BuildItem.component))
        .order_by(Build.id.desc())
    )
    return list(db.execute(stmt).scalars().all())


def get_build(db: Session, build_id: int) -> Build | None:
    """根据 ID 获取方案（含配件详情）。"""
    stmt = (
        select(Build)
        .options(selectinload(Build.items).selectinload(BuildItem.component))
        .where(Build.id == build_id)
    )
    return db.execute(stmt).scalar_one_or_none()


def create_build(db: Session, data: BuildCreate) -> Build:
    """创建装机方案，自动计算总价与总功耗。"""
    build = Build(name=data.name, description=data.description)
    db.add(build)
    db.flush()  # 获取 build.id

    total_price = Decimal("0")
    total_power = 0
    for item_data in data.items:
        component = db.get(Component, item_data.component_id)
        if component is None:
            continue
        build.items.append(
            BuildItem(
                build_id=build.id,
                component_id=item_data.component_id,
                quantity=item_data.quantity,
            )
        )
        total_price += component.price * item_data.quantity
        total_power += component.power_watt * item_data.quantity

    build.total_price = total_price
    build.total_power = total_power
    db.commit()
    db.refresh(build)
    return build


def update_build(db: Session, build_id: int, data: BuildUpdate) -> Build | None:
    """更新装机方案，若提供 items 则重建配件关联并重算总价/功耗。"""
    build = get_build(db, build_id)
    if build is None:
        return None

    if data.name is not None:
        build.name = data.name
    if data.description is not None:
        build.description = data.description

    if data.items is not None:
        # 清空旧配件，重建关联
        build.items.clear()
        db.flush()

        total_price = Decimal("0")
        total_power = 0
        for item_data in data.items:
            component = db.get(Component, item_data.component_id)
            if component is None:
                continue
            build.items.append(
                BuildItem(
                    build_id=build.id,
                    component_id=item_data.component_id,
                    quantity=item_data.quantity,
                )
            )
            total_price += component.price * item_data.quantity
            total_power += component.power_watt * item_data.quantity
        build.total_price = total_price
        build.total_power = total_power

    db.commit()
    db.refresh(build)
    return build


def delete_build(db: Session, build_id: int) -> bool:
    """删除装机方案（级联删除关联配件）。"""
    build = db.get(Build, build_id)
    if build is None:
        return False
    db.delete(build)
    db.commit()
    return True
