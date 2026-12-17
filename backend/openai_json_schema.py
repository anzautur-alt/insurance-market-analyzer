"""
Подготовка JSON Schema для OpenAI Structured Outputs (strict).
"""
from __future__ import annotations

import copy
from typing import Any, Dict, Type

from pydantic import BaseModel


def _nullable(schema_fragment: Dict[str, Any]) -> Dict[str, Any]:
    """Обернуть тип в union с null для OpenAI."""
    if "anyOf" in schema_fragment:
        return schema_fragment
    typ = schema_fragment.get("type")
    if typ is None:
        return schema_fragment
    rest = {k: v for k, v in schema_fragment.items() if k != "type"}
    return {"anyOf": [{"type": typ, **rest}, {"type": "null"}]}


def _strict_object(obj: Dict[str, Any], defs: Dict[str, Any]) -> Dict[str, Any]:
    if not obj:
        return obj
    obj = copy.deepcopy(obj)
    if "$ref" in obj:
        ref = obj["$ref"]
        key = ref.split("/")[-1]
        return _strict_object(defs[key], defs)

    if obj.get("type") == "object" or "properties" in obj:
        props = obj.get("properties", {})
        strict_props = {k: _strict_schema_node(v, defs) for k, v in props.items()}
        obj["properties"] = strict_props
        obj["required"] = list(strict_props.keys())
        obj["additionalProperties"] = False
        obj.pop("$defs", None)
        obj.pop("definitions", None)
        return obj

    if obj.get("type") == "array" and "items" in obj:
        obj["items"] = _strict_schema_node(obj["items"], defs)
        return obj

    for key in ("anyOf", "oneOf", "allOf"):
        if key in obj:
            obj[key] = [_strict_schema_node(x, defs) for x in obj[key]]
    return obj


def _strict_schema_node(node: Dict[str, Any], defs: Dict[str, Any]) -> Dict[str, Any]:
    node = copy.deepcopy(node)
    if "$ref" in node:
        ref = node["$ref"]
        key = ref.split("/")[-1]
        resolved = _strict_object(defs[key], defs)
        return resolved
    return _strict_object(node, defs)


def build_strict_json_schema(model: Type[BaseModel], *, name: str) -> Dict[str, Any]:
    """
    Схема для response_format json_schema (strict), с учётом ограничений OpenAI.
    """
    raw = model.model_json_schema(mode="serialization")
    defs = raw.pop("$defs", {})
    schema = _strict_schema_node(raw, defs)
    schema.pop("title", None)

    # OpenAI: nullable optional fields — anyOf с null
    def _apply_nullable_flags(node: Dict[str, Any], parent_key: str = ""):
        if not isinstance(node, dict):
            return
        if "properties" in node:
            for key, sub in node["properties"].items():
                if key in (
                    "company_name",
                    "product_name",
                    "property_type",
                    "tariff_name",
                    "annual_premium",
                    "insured_amount",
                    "deductible",
                    "score",
                    "product_clarity_score",
                    "visual_style_score",
                    "customer_journey_score",
                ):
                    node["properties"][key] = _nullable(sub)
                else:
                    _apply_nullable_flags(sub, key)
        if "items" in node:
            _apply_nullable_flags(node["items"])

    _apply_nullable_flags(schema)

    return {
        "name": name,
        "strict": True,
        "schema": schema,
    }