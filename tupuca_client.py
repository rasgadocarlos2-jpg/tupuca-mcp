"""Cliente Tupuca+ (abstracção de API).

Modos suportados:
- MOCK (predefinição): devolve dados de exemplo para demonstração e para
  desenvolvimento de ferramentas sem acesso à API oficial.
- OFFICIAL: usa a API da Tupuca quando houver autorização escrita e um
  TUPUCA_API_KEY no ambiente. Implementações ficam por preencher nos
  marcadores abaixo.

Definir com `TUPUCA_MODE=official` + `TUPUCA_API_KEY=...` nas variáveis
de ambiente.
"""
from __future__ import annotations

import os
import time
from typing import Any, Optional

CLIENT_MODE = os.getenv("TUPUCA_MODE", "mock").lower()
API_KEY = os.getenv("TUPUCA_API_KEY", "").strip()
BASE_URL = os.getenv("TUPUCA_API_BASE", "https://api.tupuca.com")


# ---------------------------------------------------------------------------
# MOCK DATA
# ---------------------------------------------------------------------------

_MOCK_RESTAURANTS = [
    {"id": "r_001", "name": "Kilombo Grill",    "cuisine": "Angolana",  "rating": 4.6, "eta_min": 35, "delivery_fee": 1500, "lat": -8.916, "lng": 13.204, "open": "10:00", "close": "23:00", "dietary": ["sem_gluten"]},
    {"id": "r_002", "name": "Mãe África",       "cuisine": "Angolana",  "rating": 4.8, "eta_min": 40, "delivery_fee": 1800, "lat": -8.912, "lng": 13.200, "open": "11:00", "close": "23:30", "dietary": []},
    {"id": "r_003", "name": "Sushi Luanda",     "cuisine": "Japonesa",  "rating": 4.4, "eta_min": 45, "delivery_fee": 2500, "lat": -8.918, "lng": 13.210, "open": "12:00", "close": "23:00", "dietary": ["sem_gluten"]},
    {"id": "r_004", "name": "Burger Angola",    "cuisine": "Fast food", "rating": 4.2, "eta_min": 25, "delivery_fee": 1200, "lat": -8.915, "lng": 13.205, "open": "10:00", "close": "02:00", "dietary": ["vegetariano"]},
    {"id": "r_005", "name": "O Mufete da Ilha", "cuisine": "Angolana",  "rating": 4.9, "eta_min": 50, "delivery_fee": 2000, "lat": -8.820, "lng": 13.240, "open": "11:30", "close": "22:00", "dietary": []},
    {"id": "r_006", "name": "Pizza Pronta",     "cuisine": "Italiana",  "rating": 4.3, "eta_min": 30, "delivery_fee": 1500, "lat": -8.914, "lng": 13.202, "open": "11:00", "close": "01:00", "dietary": ["vegetariano"]},
]

_MOCK_MENUS = {
    "r_001": [
        {"id": "r_001_1", "name": "Calulu de peixe", "price": 6500, "category": "Pratos principais", "available": True, "dietary": []},
        {"id": "r_001_2", "name": "Funge com muamba de galinha", "price": 5500, "category": "Pratos principais", "available": True, "dietary": []},
        {"id": "r_001_3", "name": "Gindungo caseiro", "price": 1200, "category": "Molhos", "available": True, "dietary": ["vegetariano"]},
    ],
    "r_005": [
        {"id": "r_005_1", "name": "Mufete completo (cabra + peixe grelhado + feijão)", "price": 7900, "category": "Pratos principais", "available": True, "dietary": []},
        {"id": "r_005_2", "name": "Peixe grelhado individual", "price": 5500, "category": "Pratos principais", "available": True, "dietary": ["sem_gluten"]},
        {"id": "r_005_3", "name": "Cerveja Cuca 33cl", "price": 450, "category": "Bebidas", "available": True, "dietary": []},
    ],
    "r_002": [
        {"id": "r_002_1", "name": "Mufete tradicional", "price": 8500, "category": "Pratos principais", "available": True, "dietary": []},
        {"id": "r_002_2", "name": "Moamba de ginguba", "price": 5200, "category": "Pratos principais", "available": True, "dietary": []},
    ],
    "r_006": [
        {"id": "r_006_1", "name": "Pizza margherita 30cm", "price": 3500, "category": "Pizzas", "available": True, "dietary": ["vegetariano"]},
        {"id": "r_006_2", "name": "Pizza 4 queijos 30cm", "price": 4500, "category": "Pizzas", "available": True, "dietary": ["vegetariano"]},
    ],
}

_MOCK_PHARMACIES = [
    {"id": "f_001", "name": "Farmácia Popular", "address": "Av. 4 de Fevereiro, Luanda", "is_24h": True,  "lat": -8.814, "lng": 13.235},
    {"id": "f_002", "name": "Farmácia Vida+",    "address": "Talatona, Luanda",          "is_24h": False, "lat": -8.916, "lng": 13.204},
    {"id": "f_003", "name": "Farmácia Central",  "address": "Maianga, Luanda",           "is_24h": True,  "lat": -8.825, "lng": 13.233},
]

_MOCK_MEDICINES = {
    "paracetamol": [
        {"pharmacy_id": "f_001", "pharmacy_name": "Farmácia Popular",  "is_24h": True,  "price": 450,  "requires_prescription": False},
        {"pharmacy_id": "f_002", "pharmacy_name": "Farmácia Vida+",     "is_24h": False, "price": 500,  "requires_prescription": False},
        {"pharmacy_id": "f_003", "pharmacy_name": "Farmácia Central",   "is_24h": True,  "price": 480,  "requires_prescription": False},
    ],
    "amoxicilina": [
        {"pharmacy_id": "f_001", "pharmacy_name": "Farmácia Popular",  "is_24h": True,  "price": 1800, "requires_prescription": True},
        {"pharmacy_id": "f_003", "pharmacy_name": "Farmácia Central",   "is_24h": True,  "price": 1950, "requires_prescription": True},
    ],
}

_MOCK_GROCERY_STORES = [
    {"id": "g_001", "name": "Kero Talatona", "type": "Supermercado", "lat": -8.916, "lng": 13.204},
    {"id": "g_002", "name": "Shoprite Maianga", "type": "Supermercado", "lat": -8.822, "lng": 13.232},
    {"id": "g_003", "name": "Mini-Mercado Vila", "type": "Mercearia", "lat": -8.913, "lng": 13.203},
]

_MOCK_GROCERY_PRODUCTS = {
    "g_001": [
        {"name": "Arroz UAMI 1kg", "price": 1090},
        {"name": "Leite UHT Lactiangol 1L", "price": 1290},
        {"name": "Peito frango 1kg", "price": 4290},
        {"name": "Óleo girassol 1L", "price": 1990},
    ],
    "g_002": [
        {"name": "Arroz Camil 1kg", "price": 1690},
        {"name": "Leite gordo Mimosa 1L", "price": 1790},
        {"name": "Linguiça Sanodia 1kg", "price": 3990},
    ],
}

_MOCK_PROMOTIONS = [
    {"id": "p_001", "code": "PRIMEIRA10", "title": "10% desconto primeira encomenda", "discount_pct": 10, "min_order_kz": 3000, "valid_until": "2026-12-31"},
    {"id": "p_002", "code": "ENTREGAGRATIS", "title": "Entrega grátis acima de 15.000 Kz", "discount_pct": 0, "min_order_kz": 15000, "valid_until": "2026-12-15"},
    {"id": "p_003", "code": "SUSHI20", "title": "20% desconto no Sushi Luanda", "discount_pct": 20, "restaurant_id": "r_003", "valid_until": "2026-12-10"},
    {"id": "p_004", "code": "MUFETE2X1", "title": "2 mufetes pelo preço de 1 (Mãe África)", "discount_pct": 50, "restaurant_id": "r_002", "valid_until": "2026-12-20"},
]

_MOCK_PAYMENT_METHODS = [
    {"id": "pm_mcx",   "name": "Multicaixa Express", "type": "mobile_banking", "default": True},
    {"id": "pm_cash",  "name": "Dinheiro na entrega", "type": "cash",          "default": False},
    {"id": "pm_card",  "name": "Cartão Visa/Master",  "type": "card",          "default": False},
    {"id": "pm_unite", "name": "Unitel Money",        "type": "mobile_money",  "default": False},
]


def _haversine_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    import math
    R = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlng = math.radians(lng2 - lng1)
    a = (math.sin(dlat / 2) ** 2 +
         math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) *
         math.sin(dlng / 2) ** 2)
    return 2 * R * math.asin(math.sqrt(a))


def _is_open_now(open_str: str, close_str: str) -> bool:
    now = time.localtime()
    now_min = now.tm_hour * 60 + now.tm_min
    def to_min(s: str) -> int:
        h, m = s.split(":")
        return int(h) * 60 + int(m)
    o, c = to_min(open_str), to_min(close_str)
    if c <= o:
        return now_min >= o or now_min <= c
    return o <= now_min <= c


# ---------------------------------------------------------------------------
# API surface used by server.py
# ---------------------------------------------------------------------------

async def list_restaurants(latitude: float, longitude: float, cuisine: Optional[str], limit: int,
                           dietary: Optional[str] = None, open_now: bool = False) -> list[dict[str, Any]]:
    if CLIENT_MODE == "mock":
        results = list(_MOCK_RESTAURANTS)
        if cuisine:
            results = [r for r in results if cuisine.lower() in r["cuisine"].lower()]
        if dietary:
            results = [r for r in results if dietary.lower() in r.get("dietary", [])]
        if open_now:
            results = [r for r in results if _is_open_now(r["open"], r["close"])]
        results.sort(key=lambda r: _haversine_km(latitude, longitude, r["lat"], r["lng"]))
        return results[:limit]
    raise NotImplementedError("TUPUCA_MODE=official requer implementação da API oficial.")


async def restaurant_menu(restaurant_id: str, max_items: int) -> list[dict[str, Any]]:
    if CLIENT_MODE == "mock":
        return _MOCK_MENUS.get(restaurant_id, [])[:max_items]
    raise NotImplementedError("TUPUCA_MODE=official requer implementação da API oficial.")


async def restaurant_hours(restaurant_id: str) -> dict[str, Any] | None:
    if CLIENT_MODE == "mock":
        r = next((x for x in _MOCK_RESTAURANTS if x["id"] == restaurant_id), None)
        if not r:
            return None
        return {
            "id": r["id"], "name": r["name"],
            "open": r["open"], "close": r["close"],
            "is_open_now": _is_open_now(r["open"], r["close"]),
        }
    raise NotImplementedError("TUPUCA_MODE=official requer implementação da API oficial.")


async def search_dish(query: str, max_price: Optional[float], radius_km: float, limit: int,
                      dietary: Optional[str] = None) -> list[dict[str, Any]]:
    if CLIENT_MODE == "mock":
        q = query.lower()
        out = []
        for rid, menu in _MOCK_MENUS.items():
            restaurant = next((r for r in _MOCK_RESTAURANTS if r["id"] == rid), None)
            if not restaurant:
                continue
            for item in menu:
                if q in item["name"].lower() and (max_price is None or item["price"] <= max_price):
                    if dietary and dietary.lower() not in item.get("dietary", []):
                        continue
                    out.append({
                        "dish_id": item["id"],
                        "dish_name": item["name"],
                        "price": item["price"],
                        "restaurant_id": rid,
                        "restaurant_name": restaurant["name"],
                        "eta_min": restaurant["eta_min"],
                    })
        return out[:limit]
    raise NotImplementedError("TUPUCA_MODE=official requer implementação da API oficial.")


async def compare_dish(dish_name: str, radius_km: float) -> list[dict[str, Any]]:
    if CLIENT_MODE == "mock":
        q = dish_name.lower()
        out = []
        for rid, menu in _MOCK_MENUS.items():
            restaurant = next((r for r in _MOCK_RESTAURANTS if r["id"] == rid), None)
            if not restaurant:
                continue
            for item in menu:
                if q in item["name"].lower():
                    out.append({
                        "restaurant_id": rid,
                        "restaurant_name": restaurant["name"],
                        "price": item["price"],
                        "eta_min": restaurant["eta_min"],
                        "rating": restaurant["rating"],
                    })
        return out
    raise NotImplementedError("TUPUCA_MODE=official requer implementação da API oficial.")


async def list_pharmacies(latitude: float, longitude: float, open_24h: bool, limit: int) -> list[dict[str, Any]]:
    if CLIENT_MODE == "mock":
        results = [p for p in _MOCK_PHARMACIES if (p["is_24h"] or not open_24h)]
        results.sort(key=lambda p: _haversine_km(latitude, longitude, p["lat"], p["lng"]))
        return results[:limit]
    raise NotImplementedError("TUPUCA_MODE=official requer implementação da API oficial.")


async def find_medicine(name: str, require_24h: bool) -> list[dict[str, Any]]:
    if CLIENT_MODE == "mock":
        out = _MOCK_MEDICINES.get(name.lower(), [])
        if require_24h:
            out = [o for o in out if o.get("is_24h")]
        return list(out)
    raise NotImplementedError("TUPUCA_MODE=official requer implementação da API oficial.")


async def list_grocery_stores(latitude: float, longitude: float, limit: int) -> list[dict[str, Any]]:
    if CLIENT_MODE == "mock":
        results = sorted(_MOCK_GROCERY_STORES, key=lambda g: _haversine_km(latitude, longitude, g["lat"], g["lng"]))
        return results[:limit]
    raise NotImplementedError("TUPUCA_MODE=official requer implementação da API oficial.")


async def grocery_search(store_id: str, query: str, limit: int) -> list[dict[str, Any]]:
    if CLIENT_MODE == "mock":
        q = query.lower()
        products = _MOCK_GROCERY_PRODUCTS.get(store_id, [])
        return [p for p in products if q in p["name"].lower()][:limit]
    raise NotImplementedError("TUPUCA_MODE=official requer implementação da API oficial.")


async def delivery_estimate(address: str, restaurant_id: Optional[str], store_id: Optional[str]) -> dict[str, Any]:
    if CLIENT_MODE == "mock":
        return {"address": address, "eta_min": 25, "fee_kz": 1800, "distance_km": 3.0}
    raise NotImplementedError("TUPUCA_MODE=official requer implementação da API oficial.")


async def list_promotions(restaurant_id: Optional[str] = None) -> list[dict[str, Any]]:
    if CLIENT_MODE == "mock":
        out = list(_MOCK_PROMOTIONS)
        if restaurant_id:
            out = [p for p in out if p.get("restaurant_id") in (None, restaurant_id)]
        return out
    raise NotImplementedError("TUPUCA_MODE=official requer implementação da API oficial.")


async def list_payment_methods() -> list[dict[str, Any]]:
    if CLIENT_MODE == "mock":
        return list(_MOCK_PAYMENT_METHODS)
    raise NotImplementedError("TUPUCA_MODE=official requer implementação da API oficial.")


def lookup_dish(dish_id: str) -> Optional[dict[str, Any]]:
    """Síncrono: devolve o prato pelo id (usado para adicionar ao carrinho)."""
    for rid, menu in _MOCK_MENUS.items():
        for item in menu:
            if item["id"] == dish_id:
                return {**item, "restaurant_id": rid}
    return None
