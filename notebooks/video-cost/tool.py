"""AI 影片生成點數、片長與失敗重試成本計算器。全程使用 Decimal 精確十進位運算，價格由讀者自行輸入。"""
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP


def parse_nonneg_decimal(val, name, max_val=Decimal("1e9")):
    """將字串或整數轉為有限非負 Decimal，拒絕浮點誤差與非數值輸入。"""
    if isinstance(val, bool) or isinstance(val, float):
        raise ValueError(f"{name} 請使用十進位字串或整數，避免二進位浮點誤差")
    if not isinstance(val, (str, int, Decimal)):
        raise ValueError(f"{name} 型別無效")
    try:
        dec = Decimal(str(val).strip())
    except InvalidOperation:
        raise ValueError(f"{name} 非有效十進位數值")
    if not dec.is_finite() or dec < 0 or dec > max_val:
        raise ValueError(f"{name} 必須為 0 至 {max_val} 之間的有限非負數")
    return dec


def estimate_ai_video_cost(
    target_clips,
    clip_seconds,
    billing_unit="per_second",
    credits_per_unit="10",
    price_per_credit="0.35",
    expected_reroll_multiplier="1.5",
    currency="TWD",
):
    """依讀者輸入之點數費率、計價單位與預期重試倍率，計算無重試下限與含重試預期總成本。"""
    if type(target_clips) is not int or not (0 <= target_clips <= 100000):
        raise ValueError("target_clips 必須為 0 至 100000 之間的整數")
    seconds_dec = parse_nonneg_decimal(clip_seconds, "clip_seconds", Decimal("36000"))
    if target_clips > 0 and seconds_dec == 0:
        raise ValueError("當目標片段數大於 0 時，單段秒數必須大於 0")
    if billing_unit not in {"per_second", "per_clip"}:
        raise ValueError("billing_unit 必須為 per_second 或 per_clip")
    if not isinstance(currency, str) or not (1 <= len(currency.strip()) <= 10):
        raise ValueError("幣別代碼不可為空白")

    credits_unit_dec = parse_nonneg_decimal(credits_per_unit, "credits_per_unit")
    price_credit_dec = parse_nonneg_decimal(price_per_credit, "price_per_credit")
    reroll_dec = parse_nonneg_decimal(expected_reroll_multiplier, "expected_reroll_multiplier", Decimal("100"))
    if reroll_dec < Decimal("1"):
        raise ValueError("expected_reroll_multiplier（含重試倍率）不可小於 1")

    clips_dec = Decimal(target_clips)
    usable_total_seconds = clips_dec * seconds_dec

    if billing_unit == "per_second":
        base_units = usable_total_seconds
    else:
        base_units = clips_dec

    # 每次重試皆需重新生成整支片段，因此實際生成片段次數以向上取整為整數支數列示，同時保留精確比例估算
    exact_reroll_clips = clips_dec * reroll_dec
    rounded_generation_clips = int(exact_reroll_clips.to_integral_value(rounding="ROUND_CEILING"))
    rounded_clips_dec = Decimal(rounded_generation_clips)

    if billing_unit == "per_second":
        with_reroll_units = rounded_clips_dec * seconds_dec
    else:
        with_reroll_units = rounded_clips_dec

    base_credits = (base_units * credits_unit_dec).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    reroll_credits = (with_reroll_units * credits_unit_dec).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    base_cost = (base_credits * price_credit_dec).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    reroll_cost = (reroll_credits * price_credit_dec).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    extra_reroll_cost = (reroll_cost - base_cost).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    return {
        "currency": currency.strip().upper(),
        "billing_unit": billing_unit,
        "target_usable_clips": target_clips,
        "clip_seconds": str(seconds_dec),
        "total_usable_seconds": str(usable_total_seconds),
        "estimated_total_generations": rounded_generation_clips,
        "base_no_reroll": {
            "credits": str(base_credits),
            "amount": str(base_cost),
        },
        "with_expected_rerolls": {
            "reroll_multiplier": str(reroll_dec),
            "credits": str(reroll_credits),
            "amount": str(reroll_cost),
            "extra_reroll_cost": str(extra_reroll_cost),
        },
        "disclaimer": "單價與點數規則由使用者自行輸入查核；本工具僅供離線預算試算，不提供生成服務或代付額度。",
    }
