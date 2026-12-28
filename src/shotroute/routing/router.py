from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any

from ..providers import alibaba, bytedance
from ..providers.common.http import ProviderError
from ..providers.common.media import input_mode

CATALOG_PATH = Path(__file__).resolve().parents[1] / "model_catalog.json"


def load_catalog() -> dict[str, Any]:
    return json.loads(CATALOG_PATH.read_text(encoding="utf-8-sig"))


def assess_risk(description: str) -> dict[str, Any]:
    """Estimate shot-generation risk from observable control requirements.

    This is an interpretable heuristic, not a model-quality prediction. It
    looks for relationships and required changes, and defaults to medium when
    the brief does not expose enough constraints to justify a low rating.
    """
    text = " ".join(description.casefold().split())
    if not text:
        return {
            "level": "medium",
            "confidence": "low",
            "basis": "insufficient_description",
            "dimensions": {"interaction": False, "precision": False, "sequence": False, "continuity": False, "camera_action_sync": False},
            "reasons": ["描述为空，难度未知；保守按中等风险处理"],
        }

    patterns = {
        "interaction": r"(?:两人|双人|多人|彼此|互相|交手|交接|递给|接过|\b(?:two|multiple|several) (?:people|characters|subjects)\b|\b(?:interact|hand(?:s|ing)? over|pass(?:es|ing)? to)\b)",
        "precision": r"(?:夹起|夹住|抓住|捏住|拾起|放入|放进|倒入|穿过|对准|插入|扣上|系上|打开.{0,8}(?:门|盒|瓶)|\b(?:pick up|grab|grasp|place into|pour into|thread through|insert into|align with|attach to)\b)",
        "sequence": r"(?:然后|接着|随后|再.{0,8}(?:转身|放下|走|跑|拿|打开)|先.{0,30}再|从.{1,20}变成|\b(?:then|after that|before|followed by|turns into)\b)",
        "continuity": r"(?:保持.{0,8}(?:一致|不变)|始终.{0,8}(?:同一|连续)|遮挡后|再次出现|连续性|身份一致|道具.{0,8}不变|\b(?:remain|stays) (?:the )?same|identity continuity|after (?:the )?occlusion)",
        "camera_action_sync": r"(?:同时.{0,12}(?:推近|拉远|跟拍|环绕|摇镜)|(?:推近|拉远|跟拍|环绕|摇镜).{0,16}(?:同时|随着|当.{0,8}(?:转身|跑|拿起|放下))|\b(?:while|as) (?:the )?(?:camera|subject)\b.{0,35}\b(?:moves|turns|runs|picks up|puts down)\b)",
    }
    dimensions = {name: bool(re.search(pattern, text)) for name, pattern in patterns.items()}
    camera_only = bool(re.search(
        r"(?:推近|拉远|靠近|跟拍|环绕|摇镜|固定镜头|\b(?:push[- ]in|pull[- ]out|tracking shot|orbit(?:al)? shot|pan(?:ning)?|static camera|static (?:wide|medium|close-up))\b)", text
    ))
    explicit_action = bool(re.search(
        r"(?:走|跑|转身|挥手|坐下|站起|抬起|放下|拿起|微笑|哭|说话|移动|打开|关闭|\b(?:walk|run|turns?|waves?|sits?|stands?|raises?|puts? down|picks? up|smiles?|cries|speaks?|opens?|closes?)\b)", text
    ))
    active = sum(dimensions.values())
    high_reasons = []
    if dimensions["interaction"]:
        high_reasons.append("多人交互或物体交接")
    if dimensions["precision"]:
        high_reasons.append("精确接触、操控或空间关系")
    if dimensions["sequence"] and (dimensions["continuity"] or dimensions["interaction"] or dimensions["precision"]):
        high_reasons.append("多个有先后关系的动作约束")
    if active >= 3:
        high_reasons.append(f"同时命中 {active} 类生成控制要求")

    if high_reasons:
        level = "high"
        confidence = "medium"
        basis = "multiple_control_requirements"
        reasons = high_reasons
    elif dimensions["continuity"] or dimensions["sequence"] or dimensions["camera_action_sync"] or (camera_only and (explicit_action or "靠近" in text)):
        level = "medium"
        confidence = "medium"
        basis = "temporal_or_camera_control"
        reasons = []
        if dimensions["continuity"]:
            reasons.append("要求主体、身份或道具跨时刻保持一致")
        if dimensions["sequence"]:
            reasons.append("要求动作按明确顺序发生")
        if dimensions["camera_action_sync"] or (camera_only and (explicit_action or "靠近" in text)):
            reasons.append("镜头运动与主体动作需要协调")
    elif camera_only:
        level = "low"
        confidence = "medium"
        basis = "single_camera_control"
        reasons = ["只识别到独立运镜要求，未识别到动作、交互或连续性约束"]
    elif explicit_action:
        level = "low"
        confidence = "low"
        basis = "single_action_detected"
        reasons = ["只识别到单一动作；未识别到精确交互、动作链或连续性要求"]
    else:
        level = "medium"
        confidence = "low"
        basis = "insufficient_constraints"
        reasons = ["描述未明确说明可验收的动作约束，难度未知；保守按中等风险处理"]

    return {
        "level": level,
        "confidence": confidence,
        "basis": basis,
        "dimensions": dimensions,
        "reasons": reasons,
    }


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


def _image_price(
    model: dict[str, Any], region: str, resolution: str, duration: int, ratio: str,
) -> tuple[str, float] | None:
    pricing = model.get("image_pricing", {})
    regional = pricing.get("by_region", {}).get(region)
    if regional and resolution in regional["per_second"]:
        return regional["currency"], float(regional["per_second"][resolution])
    if (duration, ratio) == (pricing.get("duration"), pricing.get("ratio")):
        if resolution in pricing.get("per_example", {}):
            return pricing["currency"], float(pricing["per_example"][resolution]) / duration
    return None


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
    media_roles: tuple[str, ...] = (),
    ratio: str = "16:9",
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

    mode = input_mode(media_roles)
    catalog = load_catalog()
    alibaba_region = alibaba_region or os.environ.get("SHOTROUTE_ALIBABA_REGION", "cn-beijing")
    if usd_to_cny is None and os.environ.get("SHOTROUTE_USD_TO_CNY"):
        usd_to_cny = float(os.environ["SHOTROUTE_USD_TO_CNY"])
    if cny_to_usd is None and os.environ.get("SHOTROUTE_CNY_TO_USD"):
        cny_to_usd = float(os.environ["SHOTROUTE_CNY_TO_USD"])

    candidates: list[dict[str, Any]] = []
    excluded: list[dict[str, str]] = []
    unpriced: list[dict[str, Any]] = []
    for model in catalog["models"]:
        if resolution not in model.get("resolutions", []):
            continue
        if media_roles:
            try:
                if model["provider"] == "alibaba":
                    alibaba.validate_image_roles(model["model_id"], media_roles, region=alibaba_region)
                else:
                    bytedance.validate_image_roles(model["model_id"], media_roles)
            except ProviderError as exc:
                excluded.append({"model": model["model_id"], "reason": str(exc)})
                continue
        elif "text-to-video" not in model.get("task_types", []):
            continue
        duration_choices = model.get("duration_choices")
        duration_range = (model.get("image_duration_range") if media_roles else None) or model.get("duration_range")
        if duration_choices and duration not in duration_choices:
            excluded.append({"model": model["model_id"], "reason": f"不支持 {duration} 秒时长"})
            continue
        if duration_range and not duration_range[0] <= duration <= duration_range[1]:
            excluded.append({"model": model["model_id"], "reason": f"时长范围为 {duration_range[0]}–{duration_range[1]} 秒"})
            continue
        if audio_mode != "any" and audio_mode not in model.get("audio_modes", []):
            excluded.append({"model": model["model_id"], "reason": f"音频模式不支持 {audio_mode}"})
            continue
        item = {
            "provider": model["provider"], "family": model["family"], "model": model["model_id"],
            "resolution": resolution, "audio_mode": audio_mode, "duration_seconds": duration,
            "quality_evidence": model.get("quality_evidence", "unknown"),
        }
        price = (_image_price(model, alibaba_region, resolution, duration, ratio)
                 if media_roles else _price(model, alibaba_region, resolution))
        if price is None:
            if media_roles:
                unpriced.append({**item, "estimated_single_attempt_cost": None, "price_status": "image_mode_unverified"})
            else:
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
                if media_roles:
                    unpriced.append({**item, "estimated_single_attempt_cost": None, "price_status": "fx_required",
                                     "source_currency": source_currency, "source_estimate": round(per_second * duration, 4),
                                     "price_source": model["image_pricing"]["source"],
                                     "price_basis": model["image_pricing"]["basis"]})
                else:
                    excluded.append({"model": model["model_id"], "reason": f"价格为 {source_currency}，目标货币为 {currency}；未配置转换汇率"})
                continue
        evidence = model["image_pricing"] if media_roles else {}
        candidates.append({
            **item, "price_per_second": per_second, "source_currency": source_currency, "fx_rate": multiplier,
            "estimated_single_attempt_cost": round(per_second * multiplier * duration, 4), "currency": currency,
            "price_source": evidence["source"] if media_roles else model["price_source"],
            "price_note": model.get("price_note"), "price_basis": evidence.get("basis") if media_roles else model.get("price_basis"),
        })
    candidates.sort(key=lambda item: (item["estimated_single_attempt_cost"], item["provider"], item["model"]))
    selected = candidates[0] if candidates else None
    policy = {"low": "budget_candidate", "medium": "short_trial_first", "high": "split_then_trial"}[risk]
    if media_roles:
        return {
            "risk": assessment, "policy": policy if selected or risk != "low" else "confirm_image_pricing",
            "input_mode": mode, "selected": selected, "alternatives": candidates[1:] + unpriced, "excluded": excluded,
            "estimate_note": "只比较有适用图片任务价格证据且可换算币种的候选；不套用文生视频价格。",
            "quality_note": "候选是目录中的本地兼容项，不证明账户权限或画质。",
            "catalog_updated": catalog.get("catalog_updated"),
        }
    return {
        "risk": assessment, "policy": policy, "selected": selected,
        "alternatives": candidates[1:], "excluded": excluded,
        "quality_note": "价格和接口能力有来源；本项目尚无镜头盲测数据，价格不代表画质排名。",
        "estimate_note": "单次生成估算，不含失败重试、素材输入费或汇率波动。",
        "catalog_updated": catalog["catalog_updated"],
    }
