"""內嵌合法合成樣本統計與資料完整度回算教學工具。缺值不補零，所有分母與異常數明確列示。"""
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP


def analyze_sample_records(records, value_field="amount_twd", group_field="industry"):
    """針對合成樣本字典清單執行精確總和、均值、中位數與分組回算檢核，排除空值與異常值而不補零。"""
    if not isinstance(records, list) or not records:
        raise ValueError("樣本清單必須為非空 list")
    if len(records) > 50000:
        raise ValueError("單次樣本筆數上限為 50000 筆")
    if not isinstance(value_field, str) or not value_field.strip():
        raise ValueError("數值欄位名稱不可為空白")
    if not isinstance(group_field, str) or not group_field.strip():
        raise ValueError("分組欄位名稱不可為空白")

    valid_values = []
    missing_count = 0
    invalid_or_negative_count = 0
    groups = {}

    for idx, rec in enumerate(records):
        if not isinstance(rec, dict):
            raise ValueError(f"第 {idx + 1} 筆資料必須為物件字典")
        raw_group = rec.get(group_field)
        group_name = str(raw_group).strip() if raw_group is not None and str(raw_group).strip() else "（未分類）"
        g_entry = groups.setdefault(
            group_name,
            {"total_rows": 0, "valid_denominator": 0, "missing_count": 0, "invalid_count": 0, "values": []},
        )
        g_entry["total_rows"] += 1

        raw_val = rec.get(value_field)
        if raw_val is None or (isinstance(raw_val, str) and raw_val.strip() == ""):
            missing_count += 1
            g_entry["missing_count"] += 1
            continue
        if isinstance(raw_val, (bool, float)):
            invalid_or_negative_count += 1
            g_entry["invalid_count"] += 1
            continue
        try:
            dec = Decimal(str(raw_val).strip())
            if not dec.is_finite() or dec < 0:
                raise InvalidOperation
        except InvalidOperation:
            invalid_or_negative_count += 1
            g_entry["invalid_count"] += 1
            continue

        valid_values.append(dec)
        g_entry["valid_denominator"] += 1
        g_entry["values"].append(dec)

    denom = len(valid_values)
    exact_sum = sum(valid_values, Decimal("0"))
    if denom > 0:
        sorted_vals = sorted(valid_values)
        mean_val = (exact_sum / Decimal(denom)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        mid = denom // 2
        if denom % 2 == 1:
            median_val = sorted_vals[mid].quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        else:
            median_val = ((sorted_vals[mid - 1] + sorted_vals[mid]) / Decimal(2)).quantize(
                Decimal("0.01"), rounding=ROUND_HALF_UP
            )
        min_val = str(sorted_vals[0])
        max_val = str(sorted_vals[-1])
    else:
        mean_val = None
        median_val = None
        min_val = None
        max_val = None

    group_summaries = []
    reconciled_denom = 0
    reconciled_sum = Decimal("0")
    for g_name in sorted(groups.keys()):
        g = groups[g_name]
        g_sum = sum(g["values"], Decimal("0"))
        reconciled_denom += g["valid_denominator"]
        reconciled_sum += g_sum
        g_mean = (
            str((g_sum / Decimal(g["valid_denominator"])).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
            if g["valid_denominator"] > 0
            else None
        )
        group_summaries.append({
            "group": g_name,
            "total_rows": g["total_rows"],
            "valid_denominator": g["valid_denominator"],
            "missing_count": g["missing_count"],
            "invalid_count": g["invalid_count"],
            "sum": str(g_sum.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)),
            "mean": g_mean,
        })

    reconciliation_passed = (
        reconciled_denom == denom
        and reconciled_sum == exact_sum
        and (denom + missing_count + invalid_or_negative_count) == len(records)
    )

    return {
        "synthetic_sample_only": True,
        "total_records": len(records),
        "valid_denominator": denom,
        "missing_count": missing_count,
        "invalid_or_negative_count": invalid_or_negative_count,
        "exact_sum": str(exact_sum.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)),
        "mean": str(mean_val) if mean_val is not None else None,
        "median": str(median_val) if median_val is not None else None,
        "min": min_val,
        "max": max_val,
        "groups": group_summaries,
        "reconciliation_passed": reconciliation_passed,
        "methodology_note": "缺值（null/空字串）與負值異常單獨列計，絕不當作 0 併入平均數與中位數分母。",
    }
