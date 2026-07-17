"""兼容性检查模块，验证装机方案配件的兼容性。

检查规则：
1. CPU 与主板接口 (socket) 必须匹配
2. 主板规格 (form_factor) 必须能装入机箱
3. 电源功率是否满足整机需求
4. 必要配件是否齐全 (CPU/主板/内存/电源)
"""
from decimal import Decimal

from sqlalchemy.orm import Session

from app.models import Component
from app.schemas import CompatibilityIssue, CompatibilityResult


# 建议电源功率系数：总功耗 × 1.5，预留余量
PSU_HEADROOM_FACTOR = 1.5
# 建议电源最低功率
MIN_RECOMMENDED_PSU = 300

# 机箱可容纳的主板规格映射（大机箱兼容小主板）
CASE_SUPPORTS = {
    "ATX": {"ATX", "mATX", "ITX"},
    "mATX": {"mATX", "ITX"},
    "ITX": {"ITX"},
}


def check_compatibility(
    components: list[Component], quantities: list[int]
) -> CompatibilityResult:
    """检查一组配件的兼容性，返回问题列表与功耗/价格汇总。

    Args:
        components: 配件列表
        quantities: 对应数量列表，与 components 等长

    Returns:
        兼容性检查结果
    """
    issues: list[CompatibilityIssue] = []
    total_price = Decimal("0")
    total_power = 0

    # 按分类归类配件
    cpus: list[Component] = []
    motherboards: list[Component] = []
    rams: list[Component] = []
    psus: list[Component] = []
    cases: list[Component] = []
    others: list[Component] = []

    for comp, qty in zip(components, quantities, strict=True):
        total_price += comp.price * qty
        total_power += comp.power_watt * qty
        # 通过 category_id 粗略归类（1=CPU 2=主板 3=内存 6=电源 7=机箱）
        if comp.category_id == 1:
            cpus.append(comp)
        elif comp.category_id == 2:
            motherboards.append(comp)
        elif comp.category_id == 3:
            rams.append(comp)
        elif comp.category_id == 6:
            psus.append(comp)
        elif comp.category_id == 7:
            cases.append(comp)
        else:
            others.append(comp)

    # 规则1: CPU 与主板接口匹配
    if cpus and motherboards:
        cpu = cpus[0]
        mb = motherboards[0]
        cpu_socket = (cpu.socket or "").strip()
        mb_socket = (mb.socket or "").strip()
        if cpu_socket and mb_socket and cpu_socket != mb_socket:
            issues.append(
                CompatibilityIssue(
                    severity="error",
                    message=f"CPU 接口({cpu_socket})与主板接口({mb_socket})不兼容，请选择相同接口的配件",
                )
            )

    # 规则2: 主板规格适配机箱
    if motherboards and cases:
        mb = motherboards[0]
        case = cases[0]
        mb_ff = (mb.form_factor or "").strip()
        case_ff = (case.form_factor or "").strip()
        if mb_ff and case_ff:
            supported = CASE_SUPPORTS.get(case_ff, set())
            if supported and mb_ff not in supported:
                issues.append(
                    CompatibilityIssue(
                        severity="error",
                        message=f"{case_ff} 机箱无法安装 {mb_ff} 主板，请更换更大机箱或更小主板",
                    )
                )

    # 规则3: 电源功率检查
    recommended_psu = max(
        int(total_power * PSU_HEADROOM_FACTOR), MIN_RECOMMENDED_PSU
    )
    if psus:
        psu = psus[0]
        # 电源 power_watt 存储为 0 表示其本身功耗不计入，需从配件的额定功率字段判断
        # 这里电源的 power_watt 实际是额定功率
        psu_watt = psu.power_watt
        if psu_watt > 0 and psu_watt < recommended_psu:
            issues.append(
                CompatibilityIssue(
                    severity="warning",
                    message=f"电源功率({psu_watt}W)可能不足，建议至少 {recommended_psu}W 电源",
                )
            )

    # 规则4: 必要配件完整性检查
    if not cpus:
        issues.append(
            CompatibilityIssue(severity="warning", message="尚未选择 CPU 处理器")
        )
    if not motherboards:
        issues.append(
            CompatibilityIssue(severity="warning", message="尚未选择主板")
        )
    if not rams:
        issues.append(
            CompatibilityIssue(severity="warning", message="尚未选择内存")
        )
    if not psus:
        issues.append(
            CompatibilityIssue(severity="warning", message="尚未选择电源")
        )

    # 规则5: 重复配件检查
    if len(cpus) > 1:
        issues.append(
            CompatibilityIssue(severity="warning", message="选择了多个 CPU，通常只需一个")
        )
    if len(motherboards) > 1:
        issues.append(
            CompatibilityIssue(severity="warning", message="选择了多个主板，通常只需一个")
        )

    has_error = any(issue.severity == "error" for issue in issues)

    return CompatibilityResult(
        is_compatible=not has_error,
        issues=issues,
        total_price=total_price,
        total_power=total_power,
        recommended_psu_watt=recommended_psu,
    )


def check_build_compatibility(
    db: Session, component_ids: list[int], quantities: list[int] | None = None
) -> CompatibilityResult:
    """根据配件 ID 列表检查兼容性。

    Args:
        db: 数据库会话
        component_ids: 配件 ID 列表
        quantities: 数量列表，默认全部为 1

    Returns:
        兼容性检查结果
    """
    if not component_ids:
        return CompatibilityResult(
            is_compatible=True,
            issues=[],
            total_price=Decimal("0"),
            total_power=0,
            recommended_psu_watt=MIN_RECOMMENDED_PSU,
        )

    if quantities is None:
        quantities = [1] * len(component_ids)

    components: list[Component] = []
    for cid in component_ids:
        comp = db.get(Component, cid)
        if comp is not None:
            components.append(comp)

    return check_compatibility(components, quantities[: len(components)])
