from datetime import datetime, timezone

def compute_signal(
    cbl_rate: float | None,
    black_rate: float | None,
    mushir_rate: float | None,
    news_pressure: str,
    admin_shock: int,
    candles: list[dict],
) -> dict:
    score = 0.0
    reasons: list[str] = []

    spread_pct = None
    if cbl_rate and black_rate and cbl_rate > 0:
        spread_pct = ((black_rate - cbl_rate) / cbl_rate) * 100.0
        if spread_pct > 15:
            score += 1.2
            reasons.append(f"فارق مرتفع عن المركزي ({spread_pct:.1f}%)")
        elif spread_pct < 5:
            score -= 0.8
            reasons.append(f"تقارب الفارق مع المركزي ({spread_pct:.1f}%)")

    mushir_diff = None
    if mushir_rate and black_rate:
        mushir_diff = mushir_rate - black_rate
        if mushir_diff > 0.08:
            score += 1.0
            reasons.append(f"المشير أعلى من العام (+{mushir_diff:.2f})")
        elif mushir_diff < -0.08:
            score -= 1.0
            reasons.append(f"المشير أدنى من العام ({mushir_diff:.2f})")

    pressure_map = {"calm": -0.6, "moderate": 0.4, "elevated": 1.3}
    score += pressure_map.get(news_pressure, 0.0)
    reasons.append(f"الضغط الإخباري: {news_pressure}")

    admin_clamped = max(-2, min(2, int(admin_shock)))
    score += admin_clamped * 1.1
    if admin_clamped < 0:
        reasons.append("قرارات إدارية/بنكية تميل للهبوط")
    elif admin_clamped > 0:
        reasons.append("قرارات إدارية/بنكية تميل للصعود")

    if len(candles) >= 2:
        prev_c = candles[-2]["close_rate"]
        last_c = candles[-1]["close_rate"]
        if prev_c > 0:
            chg = ((last_c - prev_c) / prev_c) * 100.0
            if chg > 0.5:
                score += 0.7
                reasons.append(f"زخم شموع صاعد (+{chg:.2f}%)")
            elif chg < -0.5:
                score -= 0.7
                reasons.append(f"زخم شموع هابط ({chg:.2f}%)")

    if score <= -1.2:
        action = "احتمال هبوط (راقب للشراء بعد التأكيد)"
        bias = "down"
    elif score >= 1.2:
        action = "احتمال صعود (راقب لجني الربح/البيع)"
        bias = "up"
    else:
        action = "محايد / تذبذب عرضي"
        bias = "flat"

    confidence = min(85, max(35, int(45 + abs(score) * 12)))
    return {
        "bias": bias,
        "action_hint": action,
        "score": round(score, 2),
        "confidence_pct": confidence,
        "spread_pct_vs_cbl": round(spread_pct, 2) if spread_pct is not None else None,
        "mushir_diff_vs_black": round(mushir_diff, 3) if mushir_diff is not None else None,
        "reasons": reasons,
        "evaluated_at_utc": datetime.now(timezone.utc).isoformat(),
        "disclaimer": "مؤشر استرشادي وليس توصية تداول مضمونة.",
    }
