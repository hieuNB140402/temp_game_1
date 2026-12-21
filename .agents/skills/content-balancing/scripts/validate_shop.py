"""data/shop.json checks for validate_data.py: the Shop's key store (scenes/home/ShopData.gd)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

# block -> the save currency of the key it sells (ShopData.KEY_ITEMS)
KEY_ITEMS = {"normalKey": "standardKeys", "specialKey": "goldenKeys"}
KNOWN_CURRENCIES = {"gold", "gems", "upgradeStones", "hellEmber"}   # what a key can be paid in (keys themselves cannot buy keys)


def validate_shop(data_dir: Path, boxes_doc: Dict[str, Any], errors: List[str]) -> None:
    path = data_dir / "shop.json"
    if not path.exists():
        errors.append(f"Missing required JSON file: {path}")
        return
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        errors.append(f"Invalid JSON in {path}: {exc}")
        return
    # what each chest charges when opened with its currency, per key: the single key must cost the same (kept in step with lootboxes.json)
    fallback = {}
    for box in boxes_doc.get("lootboxes", []):
        key = (box.get("cost") or {}).get("currency")
        fb = box.get("fallbackCost") or {}
        if key:
            fallback[key] = (fb.get("currency"), int(fb.get("amount", 0)))
    for block, item in KEY_ITEMS.items():
        ctx = f"shop:{block}"
        b = doc.get(block)
        if not isinstance(b, dict):
            errors.append(f"[{ctx}] missing the block")
            continue
        cur = b.get("currency")
        if cur not in KNOWN_CURRENCIES:
            errors.append(f"[{ctx}] currency '{cur}' is unknown (use one of {sorted(KNOWN_CURRENCIES)})")
        single = b.get("single")
        if not isinstance(single, int) or isinstance(single, bool) or single < 1:
            errors.append(f"[{ctx}] single must be a whole price of at least 1, got {single!r}")
            continue
        last = 1
        for i, bundle in enumerate(b.get("bundles", [])):
            count, price = bundle.get("count"), bundle.get("price")
            bctx = f"{ctx} bundle {i + 1}"
            if not isinstance(count, int) or isinstance(count, bool) or not isinstance(price, int) or isinstance(price, bool):
                errors.append(f"[{bctx}] count and price must be whole numbers, got {count!r} and {price!r}")
                continue
            if count <= last:
                errors.append(f"[{bctx}] counts must go up from 2 (after {last}), got {count}")
            last = max(last, count)
            if price < 1:
                errors.append(f"[{bctx}] price must be at least 1, got {price}")
            elif price >= single * count:
                errors.append(f"[{bctx}] {count} keys cost {price}, not less than {count} single keys ({single * count}): a bundle must be cheaper per key")
        want = fallback.get(item)
        if want is not None and want != (cur, single):
            errors.append(f"[{ctx}] the single key ({single} {cur}) must equal its chest's fallbackCost in lootboxes.json ({want[1]} {want[0]})")
