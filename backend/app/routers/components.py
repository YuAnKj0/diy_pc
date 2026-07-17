"""配件路由。"""
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app import crud, schemas
from app.core.database import get_db

router = APIRouter(prefix="/api/v1/components", tags=["配件管理"])


@router.get("", response_model=schemas.ApiResponse, summary="获取配件列表")
def list_components(
    category_id: int | None = Query(None, description="按分类ID过滤"),
    brand: str | None = Query(None, description="按品牌过滤"),
    keyword: str | None = Query(None, description="关键词搜索(名称/品牌)"),
    skip: int = Query(0, ge=0, description="跳过条数"),
    limit: int = Query(100, ge=1, le=500, description="返回条数"),
    db: Session = Depends(get_db),
):
    """查询配件列表，支持按分类、品牌、关键词过滤与分页。"""
    components = crud.get_components(
        db, category_id=category_id, brand=brand, keyword=keyword, skip=skip, limit=limit
    )
    data = [
        schemas.ComponentOut.model_validate(
            {**{"id": c.id}, **c.__dict__, "category_name": c.category.name if c.category else None}
        )
        for c in components
    ]
    return schemas.ApiResponse(success=True, data=data)


@router.get("/brands", response_model=schemas.ApiResponse, summary="获取所有品牌")
def list_brands(db: Session = Depends(get_db)):
    """获取所有配件品牌（去重），用于前端筛选。"""
    brands = crud.get_distinct_brands(db)
    return schemas.ApiResponse(success=True, data=brands)


@router.get("/{component_id}", response_model=schemas.ApiResponse, summary="获取配件详情")
def get_component(component_id: int, db: Session = Depends(get_db)):
    """根据 ID 获取配件详情。"""
    component = crud.get_component(db, component_id)
    if component is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"配件 {component_id} 不存在",
        )
    data = schemas.ComponentOut.model_validate(
        {**{"id": component.id}, **component.__dict__,
         "category_name": component.category.name if component.category else None}
    )
    return schemas.ApiResponse(success=True, data=data)


@router.post(
    "",
    response_model=schemas.ApiResponse,
    status_code=status.HTTP_201_CREATED,
    summary="创建配件",
)
def create_component(
    data: schemas.ComponentCreate, db: Session = Depends(get_db)
):
    """创建新配件。"""
    if crud.get_category(db, data.category_id) is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"分类 {data.category_id} 不存在",
        )
    component = crud.create_component(db, data)
    return schemas.ApiResponse(
        success=True,
        data=schemas.ComponentOut.model_validate(
            {**{"id": component.id}, **component.__dict__,
             "category_name": component.category.name if component.category else None}
        ),
        message="配件创建成功",
    )


@router.put("/{component_id}", response_model=schemas.ApiResponse, summary="更新配件")
def update_component(
    component_id: int,
    data: schemas.ComponentUpdate,
    db: Session = Depends(get_db),
):
    """更新配件信息，仅更新提供的字段。"""
    component = crud.update_component(db, component_id, data)
    if component is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"配件 {component_id} 不存在",
        )
    return schemas.ApiResponse(
        success=True,
        data=schemas.ComponentOut.model_validate(
            {**{"id": component.id}, **component.__dict__,
             "category_name": component.category.name if component.category else None}
        ),
        message="配件更新成功",
    )


@router.delete(
    "/{component_id}", response_model=schemas.ApiResponse, summary="删除配件"
)
def delete_component(component_id: int, db: Session = Depends(get_db)):
    """删除配件。"""
    if not crud.delete_component(db, component_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"配件 {component_id} 不存在",
        )
    return schemas.ApiResponse(success=True, message="配件删除成功")
