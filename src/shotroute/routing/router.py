from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

CATALOG_PATH = Path(__file__).resolve().parents[1] / "model_catalog.json"


def load_catalog() -> dict[str, Any]:
    return json.loads(CATALOG_PATH.read_text(encoding="utf-8-sig"))


def assess_risk(description: str) -> dict[str, Any]:
    text = description.casefold()
    high_terms = {
        "格斗", "打斗", "交锋", "两人", "双人", "多人", "追逐", "高速", "连续换位", "多人动作", "复杂动作", "爆炸", "碰撞", "翻滚",
        "fight", "combat", "battle", "two people", "two characters", "duel", "chase", "high speed", "rapid motion", "complex action", "multiple characters",
        "continuous movement", "collision", "stunt", "crowd",
    }
    medium_terms = {
        "推近", "拉远", "跟拍", "环绕", "摇镜", "表情", "微表情", "走路", "跑步", "单人动作",
        "push in", "push-in", "pull out", "pull-out", "zoom", "tracking", "orbit", "pan", "facial expression", "emotion", "walking", "running",
    }
    high = sorted(term for term in high_terms if term in text)
    if high:
        return {"level": "high", "reasons": [f"复杂动作线索：{', '.join(high)}"]}
    medium = sorted(term for term in medium_terms if term in text)
    if medium:
        return {"level": "medium", "reasons": [f"镜头或状态变化：{', '.join(medium)}"]}
    if len(text.strip()) < 10:
        return {"level": "medium", "reasons": ["描述信息不足，按中等风险处理"]}
    return {"level": "low", "reasons": ["未发现复杂动作或连续性线索；分类仅作初筛"]}


def _price(model: dict[str, Any], region: str, resolution: str) -> tuple[str, float] | None:
    if model["provider"] == "bytedance":
        amount = model.get("per_second", {}).get(resolution)
        return (model["currency"], float(amount)) if amount is not None else None
    regional = model.get("price_by_region", {})
    price = regional.get(region) or regional.get("global")
    if not price:
        return None
    amount = price.get("per_second", {}).get(resolution)
    return (price["currency"], float(amount)) if amount is not None else None


def route_shot(
    description: str,
    *,
    risk: str = "auto",
    duration: int = 5,
    resolution: str = "720P",
    audio_mode: str = "any",
    currency: str = "CNY",
    usd_to_cny: float | None = None,
    cny_to_usd: float | None = None,
    alibaba_region: str | None = None,
) -> dict[str, Any]:
    if duration <= 0:
        raise ValueError("duration must be positive")
    resolution = resolution.upper()
    if audio_mode not in {"any", "with", "silent"}:
        raise ValueError("audio_mode must be any, with, or silent")
    if risk == "auto":
        assessment = assess_risk(description)
        risk = assessment["level"]
    elif risk in {"low", "medium", "high"}:
        assessment = {"level": risk, "reasons": ["由 Skill 或用户明确标注"]}
    else:
        raise ValueError("risk must be auto, low, medium, or high")

    catalog = load_catalog()
    alibaba_region = alibaba_region or os.environ.get("SHOTROUTE_ALIBABA_REGION", "cn-beijing")
    if usd_to_cny is None and os.environ.get("SHOTROUTE_USD_TO_CNY"):
        usd_to_cny = float(os.environ["SHOTROUTE_USD_TO_CNY"])
    if cny_to_usd is None and os.environ.get("SHOTROUTE_CNY_TO_USD"):
        cny_to_usd = float(os.environ["SHOTROUTE_CNY_TO_USD"])

    candidates: list[dict[str, Any]] = []
    excluded: list[dict[str, str]] = []
    for model in catalog["models"]:
        if "text-to-video" not in model.get("task_types", []) or resolution not in model.get("resolutions", []):
            continue
        duration_choices = model.get("duration_choices")
        duration_range = model.get("duration_range")
        if duration_choices and duration not in duration_choices:
            excluded.append({"model": model["model_id"], "reason": f"不支持 {duration} 秒时长"})
            continue
        if duration_range and not duration_range[0] <= duration <= duration_range[1]:
            excluded.append({"model": model["model_id"], "reason": f"时长范围为 {duration_range[0]}–{duration_range[1]} 秒"})
            continue
        if audio_mode != "any" and audio_mode not in model.get("audio_modes", []):
            excluded.append({"model": model["model_id"], "reason": f"音频模式不支持 {audio_mode}"})
            continue
        price = _price(model, alibaba_region, resolution)
        if price is None:
            excluded.append({"model": model["model_id"], "reason": f"{resolution} 的官方单价未收录"})
            continue
        source_currency, per_second = price
        multiplier = 1.0
        if source_currency != currency:
            if source_currency == "USD" and currency == "CNY" and usd_to_cny:
                multiplier = usd_to_cny
            elif source_currency == "CNY" and currency == "USD" and cny_to_usd:
                multiplier = cny_to_usd
            else:
                excluded.append({"model": model["model_id"], "reason": f"价格为 {source_currency}，目标货币为 {currency}；未配置转换汇率"})
                continue
        candidates.append({
            "provider": model["provider"], "family": model["family"], "model": model["model_id"],
            "resolution": resolution, "audio_mode": audio_mode, "duration_seconds": duration, "price_per_second": per_second,
            "source_currency": source_currency, "fx_rate": multiplier,
            "estimated_single_attempt_cost": round(per_second * multiplier * duration, 4),
            "currency": currency, "price_source": model["price_source"], "price_note": model.get("price_note"), "price_basis": model.get("price_basis"),
            "quality_evidence": model.get("quality_evidence", "unknown"),
        })
    candidates.sort(key=lambda item: (item["estimated_single_attempt_cost"], item["provider"], item["model"]))
    selected = candidates[0] if candidates else None
    policy = {"low": "budget_candidate", "medium": "short_trial_first", "high": "split_then_trial"}[risk]
    return {
        "risk": assessment, "policy": policy, "selected": selected,
        "alternatives": candidates[1:], "excluded": excluded,
        "quality_note": "价格和接口能力有来源；本项目尚无镜头盲测数据，价格不代表画质排名。",
        "estimate_note": "单次生成估算，不含失败重试、素材输入费或汇率波动。",
        "catalog_updated": catalog["catalog_updated"],
    }
