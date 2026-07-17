"""配件分类路由。"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import crud, schemas
from app.core.database import get_db

router = APIRouter(prefix="/api/v1/categories", tags=["配件分类"])


@router.get("", response_model=schemas.ApiResponse, summary="获取所有分类")
def list_categories(db: Session = Depends(get_db)):
    """获取所有配件分类，按 sort_order 排序。"""
    categories = crud.get_categories(db)
    data = [schemas.CategoryOut.model_validate(c) for c in categories]
    return schemas.ApiResponse(success=True, data=data)


@router.get("/{category_id}", response_model=schemas.ApiResponse, summary="获取分类详情")
def get_category(category_id: int, db: Session = Depends(get_db)):
    """根据 ID 获取分类详情。"""
    category = crud.get_category(db, category_id)
    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"分类 {category_id} 不存在",
        )
    return schemas.ApiResponse(
        success=True, data=schemas.CategoryOut.model_validate(category)
    )


@router.post(
    "",
    response_model=schemas.ApiResponse,
    status_code=status.HTTP_201_CREATED,
    summary="创建分类",
)
def create_category(
    data: schemas.CategoryCreate, db: Session = Depends(get_db)
):
    """创建新的配件分类。"""
    if crud.get_category_by_code(db, data.code) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"分类编码 {data.code} 已存在",
        )
    category = crud.create_category(db, data)
    return schemas.ApiResponse(
        success=True,
        data=schemas.CategoryOut.model_validate(category),
        message="分类创建成功",
    )


@router.delete(
    "/{category_id}", response_model=schemas.ApiResponse, summary="删除分类"
)
def delete_category(category_id: int, db: Session = Depends(get_db)):
    """删除分类。若有关联配件则数据库会阻止删除。"""
    try:
        deleted = crud.delete_category(db, category_id)
    except Exception as exc:  # 外键约束冲突
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="该分类下仍有配件，无法删除",
        ) from exc
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"分类 {category_id} 不存在",
        )
    return schemas.ApiResponse(success=True, message="分类删除成功")
