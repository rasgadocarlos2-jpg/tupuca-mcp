"""Storage local para o Tupuca+ MCP (scaffold).

Persiste carrinho, encomendas, favoritos e avaliações num ficheiro JSON em
`~/.tupuca-mcp/state.json`. Simples por desenho; no modo OFFICIAL este
módulo é substituído por chamadas à API Tupuca.
"""
from __future__ import annotations

import json
import os
import time
import uuid
from pathlib import Path
from typing import Any

_DIR = Path(os.path.expanduser("~")) / ".tupuca-mcp"
_FILE = _DIR / "state.json"

_DEFAULT: dict[str, Any] = {
    "cart": {"items": [], "restaurant_id": None, "store_id": None},
    "orders": [],
    "favorites": {"restaurants": [], "dishes": [], "pharmacies": []},
    "ratings": [],
}


def _load() -> dict[str, Any]:
    if not _FILE.exists():
        return json.loads(json.dumps(_DEFAULT))
    try:
        with _FILE.open("r", encoding="utf-8") as fh:
            data = json.load(fh)
        for k, v in _DEFAULT.items():
            data.setdefault(k, json.loads(json.dumps(v)))
        return data
    except Exception:
        return json.loads(json.dumps(_DEFAULT))


def _save(data: dict[str, Any]) -> None:
    _DIR.mkdir(parents=True, exist_ok=True)
    with _FILE.open("w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)


# ---------------------------------------------------------------- CART

def cart_view() -> dict[str, Any]:
    state = _load()
    cart = state["cart"]
    total = sum(float(i.get("price", 0)) * int(i.get("qty", 1)) for i in cart["items"])
    return {**cart, "total_kz": total, "item_count": len(cart["items"])}


def cart_add(item_name: str, price_kz: float, qty: int = 1,
             restaurant_id: str | None = None, store_id: str | None = None,
             notes: str | None = None) -> dict[str, Any]:
    state = _load()
    cart = state["cart"]
    if restaurant_id and cart["restaurant_id"] and cart["restaurant_id"] != restaurant_id:
        raise ValueError("Carrinho já tem itens de outro restaurante. Esvazia primeiro.")
    if store_id and cart["store_id"] and cart["store_id"] != store_id:
        raise ValueError("Carrinho já tem itens de outra mercearia. Esvazia primeiro.")
    cart["restaurant_id"] = cart["restaurant_id"] or restaurant_id
    cart["store_id"] = cart["store_id"] or store_id
    cart["items"].append({
        "name": item_name, "price": price_kz, "qty": qty, "notes": notes,
        "added_at": int(time.time()),
    })
    _save(state)
    return cart_view()


def cart_remove(index: int) -> dict[str, Any]:
    state = _load()
    items = state["cart"]["items"]
    if not 0 <= index < len(items):
        raise ValueError(f"Índice {index} fora do intervalo (0..{len(items)-1}).")
    items.pop(index)
    if not items:
        state["cart"]["restaurant_id"] = None
        state["cart"]["store_id"] = None
    _save(state)
    return cart_view()


def cart_clear() -> None:
    state = _load()
    state["cart"] = json.loads(json.dumps(_DEFAULT["cart"]))
    _save(state)


# ---------------------------------------------------------------- ORDERS

def place_order(address: str, payment_method: str = "Multicaixa Express",
                scheduled_for: str | None = None) -> dict[str, Any]:
    state = _load()
    cart = state["cart"]
    if not cart["items"]:
        raise ValueError("Carrinho vazio. Adiciona itens antes de encomendar.")
    subtotal = sum(float(i["price"]) * int(i["qty"]) for i in cart["items"])
    delivery_fee = 1800
    total = subtotal + delivery_fee
    order = {
        "id": "o_" + uuid.uuid4().hex[:8],
        "items": list(cart["items"]),
        "restaurant_id": cart["restaurant_id"],
        "store_id": cart["store_id"],
        "address": address,
        "payment_method": payment_method,
        "subtotal_kz": subtotal,
        "delivery_fee_kz": delivery_fee,
        "total_kz": total,
        "status": "agendado" if scheduled_for else "a_preparar",
        "scheduled_for": scheduled_for,
        "created_at": int(time.time()),
        "eta_min": 35,
        "courier": {"name": "José P.", "phone": "+244 9XX XXX XXX", "lat": -8.914, "lng": 13.204} if not scheduled_for else None,
    }
    state["orders"].insert(0, order)
    state["cart"] = json.loads(json.dumps(_DEFAULT["cart"]))
    _save(state)
    return order


def order_status(order_id: str) -> dict[str, Any] | None:
    state = _load()
    for o in state["orders"]:
        if o["id"] == order_id:
            return o
    return None


def order_history(limit: int = 10) -> list[dict[str, Any]]:
    state = _load()
    return state["orders"][:limit]


def reorder(order_id: str) -> dict[str, Any]:
    state = _load()
    src = next((o for o in state["orders"] if o["id"] == order_id), None)
    if not src:
        raise ValueError(f"Encomenda {order_id} não encontrada.")
    state["cart"] = {
        "items": [{**i, "added_at": int(time.time())} for i in src["items"]],
        "restaurant_id": src.get("restaurant_id"),
        "store_id": src.get("store_id"),
    }
    _save(state)
    return cart_view()


def rate_order(order_id: str, stars: int, comment: str | None = None) -> dict[str, Any]:
    if not 1 <= stars <= 5:
        raise ValueError("A nota tem de estar entre 1 e 5.")
    state = _load()
    rating = {
        "order_id": order_id, "stars": stars, "comment": comment,
        "created_at": int(time.time()),
    }
    state["ratings"].append(rating)
    _save(state)
    return rating


# ---------------------------------------------------------------- FAVORITES

def favorites_add(kind: str, identifier: str, label: str | None = None) -> list[dict[str, Any]]:
    if kind not in ("restaurants", "dishes", "pharmacies"):
        raise ValueError("kind deve ser 'restaurants', 'dishes' ou 'pharmacies'.")
    state = _load()
    bucket = state["favorites"][kind]
    if not any(f["id"] == identifier for f in bucket):
        bucket.append({"id": identifier, "label": label or identifier, "added_at": int(time.time())})
        _save(state)
    return bucket


def favorites_list(kind: str | None = None) -> dict[str, list[dict[str, Any]]]:
    state = _load()
    if kind:
        return {kind: state["favorites"].get(kind, [])}
    return state["favorites"]


def favorites_remove(kind: str, identifier: str) -> list[dict[str, Any]]:
    state = _load()
    bucket = state["favorites"].get(kind, [])
    state["favorites"][kind] = [f for f in bucket if f["id"] != identifier]
    _save(state)
    return state["favorites"][kind]
