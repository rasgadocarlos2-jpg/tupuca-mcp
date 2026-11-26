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
from typing import Any, Optional

CLIENT_MODE = os.getenv("TUPUCA_MODE", "mock").lower()
API_KEY = os.getenv("TUPUCA_API_KEY", "").strip()
BASE_URL = os.getenv("TUPUCA_API_BASE", "https://api.tupuca.com")


# ---------------------------------------------------------------------------
# MOCK DATA
# ---------------------------------------------------------------------------

_MOCK_RESTAURANTS = [
    {"id": "r_001", "name": "Kilombo Grill", "cuisine": "Angolana", "rating": 4.6, "eta_min": 35, "delivery_fee": 1500, "lat": -8.916, "lng": 13.204},
    {"id": "r_002", "name": "Mãe África", "cuisine": "Angolana", "rating": 4.8, "eta_min": 40, "delivery_fee": 1800, "lat": -8.912, "lng": 13.200},
    {"id": "r_003", "name": "Sushi Luanda", "cuisine": "Japonesa", "rating": 4.4, "eta_min": 45, "delivery_fee": 2500, "lat": -8.918, "lng": 13.210},
    {"id": "r_004", "name": "Burger Angola", "cuisine": "Fast food", "rating": 4.2, "eta_min": 25, "delivery_fee": 1200, "lat": -8.915, "lng": 13.205},
    {"id": "r_005", "name": "O Mufete da Ilha", "cuisine": "Angolana", "rating": 4.9, "eta_min": 50, "delivery_fee": 2000, "lat": -8.820, "lng": 13.240},
    {"id": "r_006", "name": "Pizza Pronta", "cuisine": "Italiana", "rating": 4.3, "eta_min": 30, "delivery_fee": 1500, "lat": -8.914, "lng": 13.202},
]

_MOCK_MENUS = {
    "r_001": [
        {"name": "Calulu de peixe", "price": 6500, "category": "Pratos principais", "available": True},
        {"name": "Funge com muamba de galinha", "price": 5500, "category": "Pratos principais", "available": True},
        {"name": "Gindungo caseiro", "price": 1200, "category": "Molhos", "available": True},
    ],
    "r_005": [
        {"name": "Mufete completo (cabra + peixe grelhado + feijão)", "price": 7900, "category": "Pratos principais", "available": True},
        {"name": "Peixe grelhado individual", "price": 5500, "category": "Pratos principais", "available": True},
        {"name": "Cerveja Cuca 33cl", "price": 450, "category": "Bebidas", "available": True},
    ],
    "r_002": [
        {"name": "Mufete tradicional", "price": 8500, "category": "Pratos principais", "available": True},
        {"name": "Moamba de ginguba", "price": 5200, "category": "Pratos principais", "available": True},
    ],
    "r_006": [
        {"name": "Pizza margherita 30cm", "price": 3500, "category": "Pizzas", "available": True},
        {"name": "Pizza 4 queijos 30cm", "price": 4500, "category": "Pizzas", "available": True},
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


def _haversine_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    import math
    R = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlng = math.radians(lng2 - lng1)
    a = (math.sin(dlat / 2) ** 2 +
         math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) *
         math.sin(dlng / 2) ** 2)
    return 2 * R * math.asin(math.sqrt(a))


# ---------------------------------------------------------------------------
# API surface used by server.py
# ---------------------------------------------------------------------------

async def list_restaurants(latitude: float, longitude: float, cuisine: Optional[str], limit: int) -> list[dict[str, Any]]:
    if CLIENT_MODE == "mock":
        results = list(_MOCK_RESTAURANTS)
        if cuisine:
            results = [r for r in results if cuisine.lower() in r["cuisine"].lower()]
        results.sort(key=lambda r: _haversine_km(latitude, longitude, r["lat"], r["lng"]))
        return results[:limit]
    raise NotImplementedError("TUPUCA_MODE=official requer implementação da API oficial.")


async def restaurant_menu(restaurant_id: str, max_items: int) -> list[dict[str, Any]]:
    if CLIENT_MODE == "mock":
        return _MOCK_MENUS.get(restaurant_id, [])[:max_items]
    raise NotImplementedError("TUPUCA_MODE=official requer implementação da API oficial.")


async def search_dish(query: str, max_price: Optional[float], radius_km: float, limit: int) -> list[dict[str, Any]]:
    if CLIENT_MODE == "mock":
        q = query.lower()
        out = []
        for rid, menu in _MOCK_MENUS.items():
            restaurant = next((r for r in _MOCK_RESTAURANTS if r["id"] == rid), None)
            if not restaurant:
                continue
            for item in menu:
                if q in item["name"].lower() and (max_price is None or item["price"] <= max_price):
                    out.append({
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
        # Mock heurístico: distância ~3km, 25 min, taxa 1800 Kz
        return {"address": address, "eta_min": 25, "fee_kz": 1800, "distance_km": 3.0}
    raise NotImplementedError("TUPUCA_MODE=official requer implementação da API oficial.")
