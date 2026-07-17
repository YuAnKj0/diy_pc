"""Pydantic 数据校验模型 (Schema)，用于 API 请求与响应。"""
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


# ============================================================
# 通用响应模型
# ============================================================
class ApiResponse(BaseModel):
    """统一 API 响应封装。"""
    success: bool = True
    data: object | None = None
    message: str | None = None


# ============================================================
# 分类 Schema
# ============================================================
class CategoryBase(BaseModel):
    name: str = Field(..., max_length=50, description="分类名称")
    code: str = Field(..., max_length=30, description="分类编码")
    icon: str | None = Field(None, max_length=50, description="图标")
    sort_order: int = Field(0, description="排序")
    description: str | None = Field(None, max_length=200, description="描述")


class CategoryCreate(CategoryBase):
    pass


class CategoryOut(CategoryBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime


# ============================================================
# 配件 Schema
# ============================================================
class ComponentBase(BaseModel):
    category_id: int = Field(..., description="分类ID")
    name: str = Field(..., max_length=100, description="配件名称")
    brand: str = Field(..., max_length=50, description="品牌")
    model: str | None = Field(None, max_length=100, description="型号")
    price: Decimal = Field(..., ge=0, description="价格(元)")
    power_watt: int = Field(0, ge=0, description="功耗(W)")
    stock: int = Field(0, ge=0, description="库存")
    socket: str | None = Field(None, max_length=30, description="接口类型")
    form_factor: str | None = Field(None, max_length=30, description="规格")
    image_url: str | None = Field(None, max_length=255, description="图片地址")
    description: str | None = Field(None, description="详细描述")
    is_active: int = Field(1, description="是否上架")


class ComponentCreate(ComponentBase):
    pass


class ComponentUpdate(BaseModel):
    """配件更新（所有字段可选）。"""
    category_id: int | None = None
    name: str | None = Field(None, max_length=100)
    brand: str | None = Field(None, max_length=50)
    model: str | None = Field(None, max_length=100)
    price: Decimal | None = Field(None, ge=0)
    power_watt: int | None = Field(None, ge=0)
    stock: int | None = Field(None, ge=0)
    socket: str | None = None
    form_factor: str | None = None
    image_url: str | None = None
    description: str | None = None
    is_active: int | None = None


class ComponentOut(ComponentBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime
    updated_at: datetime
    category_name: str | None = None


# ============================================================
# 装机方案 Schema
# ============================================================
class BuildItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    component_id: int
    quantity: int
    component: ComponentOut | None = None


class BuildItemCreate(BaseModel):
    component_id: int = Field(..., description="配件ID")
    quantity: int = Field(1, ge=1, description="数量")


class BuildBase(BaseModel):
    name: str = Field(..., max_length=100, description="方案名称")
    description: str | None = Field(None, description="方案描述")


class BuildCreate(BuildBase):
    items: list[BuildItemCreate] = Field(default_factory=list, description="配件列表")


class BuildUpdate(BaseModel):
    name: str | None = Field(None, max_length=100)
    description: str | None = None
    items: list[BuildItemCreate] | None = None


class BuildOut(BuildBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    total_price: Decimal
    total_power: int
    created_at: datetime
    updated_at: datetime
    items: list[BuildItemOut] = []


# ============================================================
# 兼容性检查结果 Schema
# ============================================================
class CompatibilityIssue(BaseModel):
    """兼容性问题。"""
    severity: str = Field(..., description="问题级别: error/warning")
    message: str = Field(..., description="问题描述")


class CompatibilityResult(BaseModel):
    """兼容性检查结果。"""
    is_compatible: bool = Field(..., description="是否完全兼容(无 error)")
    issues: list[CompatibilityIssue] = Field(default_factory=list, description="问题列表")
    total_price: Decimal = Field(..., description="方案总价")
    total_power: int = Field(..., description="方案总功耗")
    recommended_psu_watt: int = Field(..., description="建议电源功率(W)")
