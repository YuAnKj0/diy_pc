"""装机方案路由。"""
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app import crud, schemas
from app.compatibility import check_build_compatibility
from app.core.database import get_db

router = APIRouter(prefix="/api/v1/builds", tags=["装机方案"])


class CheckRequest(BaseModel):
    """兼容性检查请求体。"""
    component_ids: list[int] = Field(..., description="配件ID列表")
    quantities: list[int] | None = Field(None, description="数量列表，默认全为1")


@router.get("", response_model=schemas.ApiResponse, summary="获取所有装机方案")
def list_builds(db: Session = Depends(get_db)):
    """获取所有装机方案（含配件详情）。"""
    builds = crud.get_builds(db)
    data = [schemas.BuildOut.model_validate(b) for b in builds]
    return schemas.ApiResponse(success=True, data=data)


@router.get("/{build_id}", response_model=schemas.ApiResponse, summary="获取方案详情")
def get_build(build_id: int, db: Session = Depends(get_db)):
    """根据 ID 获取装机方案详情。"""
    build = crud.get_build(db, build_id)
    if build is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"方案 {build_id} 不存在",
        )
    return schemas.ApiResponse(
        success=True, data=schemas.BuildOut.model_validate(build)
    )


@router.post(
    "",
    response_model=schemas.ApiResponse,
    status_code=status.HTTP_201_CREATED,
    summary="创建装机方案",
)
def create_build(data: schemas.BuildCreate, db: Session = Depends(get_db)):
    """创建装机方案，自动计算总价与总功耗。"""
    build = crud.create_build(db, data)
    return schemas.ApiResponse(
        success=True,
        data=schemas.BuildOut.model_validate(build),
        message="方案创建成功",
    )


@router.put("/{build_id}", response_model=schemas.ApiResponse, summary="更新方案")
def update_build(
    build_id: int, data: schemas.BuildUpdate, db: Session = Depends(get_db)
):
    """更新装机方案，可修改名称、描述及配件列表。"""
    build = crud.update_build(db, build_id, data)
    if build is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"方案 {build_id} 不存在",
        )
    return schemas.ApiResponse(
        success=True,
        data=schemas.BuildOut.model_validate(build),
        message="方案更新成功",
    )


@router.delete("/{build_id}", response_model=schemas.ApiResponse, summary="删除方案")
def delete_build(build_id: int, db: Session = Depends(get_db)):
    """删除装机方案（级联删除配件关联）。"""
    if not crud.delete_build(db, build_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"方案 {build_id} 不存在",
        )
    return schemas.ApiResponse(success=True, message="方案删除成功")


@router.post("/check", response_model=schemas.ApiResponse, summary="兼容性检查")
def check_compatibility(req: CheckRequest, db: Session = Depends(get_db)):
    """检查一组配件的兼容性，返回问题列表、总价、总功耗及建议电源功率。

    检查项：
    - CPU 与主板接口是否匹配
    - 主板规格是否适配机箱
    - 电源功率是否充足
    - 必要配件是否齐全
    """
    result = check_build_compatibility(db, req.component_ids, req.quantities)
    return schemas.ApiResponse(success=True, data=result)
