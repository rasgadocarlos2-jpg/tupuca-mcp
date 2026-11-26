#!/usr/bin/env python3
"""Tupuca+ MCP (scaffold).

Servidor MCP para a Tupuca+ (super-app angolana de delivery: restaurantes,
mercearias, farmácias). Este repositório é um SCAFFOLD: as ferramentas estão
definidas com contratos claros mas devolvem dados de exemplo ("mock") até
existir autorização da Tupuca para usar a API oficial.

Quando a API oficial estiver disponível, basta substituir `tupuca_client.py`
com implementações reais; as ferramentas MCP não mudam.

Contacto: rasgadocarlos2@gmail.com
"""
from __future__ import annotations

import os
from typing import Optional

from mcp.server.fastmcp import FastMCP

from tupuca_client import (
    list_restaurants,
    restaurant_menu,
    search_dish,
    compare_dish,
    list_pharmacies,
    find_medicine,
    list_grocery_stores,
    grocery_search,
    delivery_estimate,
    CLIENT_MODE,
)

mcp = FastMCP("tupuca")

DEFAULT_LAT = float(os.getenv("TUPUCA_DEFAULT_LAT", "-8.914876"))  # Talatona, Luanda
DEFAULT_LNG = float(os.getenv("TUPUCA_DEFAULT_LNG", "13.203437"))


def _warning_line() -> str:
    if CLIENT_MODE == "mock":
        return "⚠ Modo MOCK: dados ilustrativos. Aguarda autorização oficial da Tupuca para dados reais."
    return ""


def _fmt_price(kz) -> str:
    try:
        return f"{int(float(kz)):,} Kz".replace(",", ".")
    except Exception:
        return f"{kz} Kz"


@mcp.tool()
async def tupuca_list_restaurants(
    latitude: float = DEFAULT_LAT,
    longitude: float = DEFAULT_LNG,
    cuisine: Optional[str] = None,
    limit: int = 20,
) -> str:
    """Lista restaurantes Tupuca+ próximos das coordenadas, opcionalmente filtrados por tipo de cozinha."""
    results = await list_restaurants(latitude, longitude, cuisine, limit)
    if not results:
        return "Nenhum restaurante encontrado para esta localização."
    lines = [_warning_line(), f"Restaurantes Tupuca+ ({len(results)}):"] if _warning_line() else [f"Restaurantes Tupuca+ ({len(results)}):"]
    for r in results:
        rating = f" ★{r.get('rating'):.1f}" if r.get("rating") else ""
        eta = f" ~{r.get('eta_min')}min" if r.get("eta_min") else ""
        fee = f" entrega {_fmt_price(r.get('delivery_fee'))}" if r.get("delivery_fee") is not None else ""
        lines.append(f"- {r.get('name')} ({r.get('cuisine') or 'n/d'}){rating}{eta}{fee} (id: {r.get('id')})")
    return "\n".join(lines)


@mcp.tool()
async def tupuca_restaurant_menu(restaurant_id: str, max_items: int = 30) -> str:
    """Carta completa de um restaurante: nomes, preços, categoria, disponibilidade."""
    items = await restaurant_menu(restaurant_id, max_items)
    if not items:
        return f"Não encontrei a carta do restaurante {restaurant_id}."
    lines = [_warning_line(), f"Carta ({len(items)} pratos):"] if _warning_line() else [f"Carta ({len(items)} pratos):"]
    for item in items:
        stock = "" if item.get("available", True) else " [esgotado]"
        lines.append(f"- {item.get('name')} ({item.get('category') or 'n/d'}): {_fmt_price(item.get('price'))}{stock}")
    return "\n".join(lines)


@mcp.tool()
async def tupuca_search_dish(
    query: str,
    max_price_kz: Optional[float] = None,
    radius_km: float = 5.0,
    limit: int = 10,
) -> str:
    """Procura um prato ('mufete', 'funge', 'pizza') em todos os restaurantes do raio, com filtro de preço opcional."""
    if len(query.strip()) < 2:
        raise ValueError("A pesquisa precisa de pelo menos 2 caracteres.")
    results = await search_dish(query, max_price_kz, radius_km, limit)
    if not results:
        return f"Não encontrei '{query}' nos restaurantes do raio de {radius_km} km."
    lines = [_warning_line()] if _warning_line() else []
    lines.append(f"Resultados para '{query}' ({len(results)}):")
    for r in results:
        lines.append(f"- {r.get('dish_name')} em {r.get('restaurant_name')}: {_fmt_price(r.get('price'))} | ~{r.get('eta_min','n/d')}min")
    return "\n".join(lines)


@mcp.tool()
async def tupuca_compare_dish(dish_name: str, radius_km: float = 5.0) -> str:
    """Compara o mesmo prato em vários restaurantes: preço, tempo de entrega, rating."""
    results = await compare_dish(dish_name, radius_km)
    if not results:
        return f"Não há dados suficientes para comparar '{dish_name}'."
    lines = [_warning_line()] if _warning_line() else []
    lines.append(f"Comparação de '{dish_name}' ({len(results)} ofertas):")
    for r in sorted(results, key=lambda x: x.get("price", 1e9)):
        rating = f" ★{r.get('rating'):.1f}" if r.get("rating") else ""
        lines.append(f"- {r.get('restaurant_name')}{rating}: {_fmt_price(r.get('price'))} | ~{r.get('eta_min','n/d')}min")
    return "\n".join(lines)


@mcp.tool()
async def tupuca_list_pharmacies(
    latitude: float = DEFAULT_LAT,
    longitude: float = DEFAULT_LNG,
    open_24h: bool = False,
    limit: int = 10,
) -> str:
    """Lista farmácias disponíveis na Tupuca+, com opção de filtrar só as 24 h."""
    results = await list_pharmacies(latitude, longitude, open_24h, limit)
    if not results:
        return "Nenhuma farmácia encontrada."
    lines = [_warning_line()] if _warning_line() else []
    lines.append(f"Farmácias {'(24h)' if open_24h else ''} ({len(results)}):")
    for p in results:
        lines.append(f"- {p.get('name')} (id: {p.get('id')}) — {p.get('address') or 'n/d'}" + (" · 24h" if p.get("is_24h") else ""))
    return "\n".join(lines)


@mcp.tool()
async def tupuca_find_medicine(name: str, require_24h: bool = False) -> str:
    """Procura um medicamento nas farmácias Tupuca+: quais o têm, preço, se precisa de receita."""
    if len(name.strip()) < 2:
        raise ValueError("Indica o nome do medicamento (mínimo 2 caracteres).")
    results = await find_medicine(name, require_24h)
    if not results:
        return f"Não encontrei '{name}' nas farmácias Tupuca+."
    lines = [_warning_line()] if _warning_line() else []
    lines.append(f"'{name}' disponível em {len(results)} farmácia(s):")
    for r in sorted(results, key=lambda x: x.get("price", 1e9)):
        rx = " [precisa de receita]" if r.get("requires_prescription") else ""
        h24 = " · 24h" if r.get("is_24h") else ""
        lines.append(f"- {r.get('pharmacy_name')}{h24}: {_fmt_price(r.get('price'))}{rx}")
    return "\n".join(lines)


@mcp.tool()
async def tupuca_list_grocery_stores(
    latitude: float = DEFAULT_LAT,
    longitude: float = DEFAULT_LNG,
    limit: int = 10,
) -> str:
    """Lista mercearias/supermercados dentro da Tupuca+."""
    results = await list_grocery_stores(latitude, longitude, limit)
    if not results:
        return "Nenhuma mercearia encontrada."
    lines = [_warning_line()] if _warning_line() else []
    lines.append(f"Mercearias Tupuca+ ({len(results)}):")
    for g in results:
        lines.append(f"- {g.get('name')} (id: {g.get('id')}) — {g.get('type') or 'mercearia'}")
    return "\n".join(lines)


@mcp.tool()
async def tupuca_grocery_search(store_id: str, query: str, limit: int = 20) -> str:
    """Procura produtos dentro de uma mercearia Tupuca+ por nome."""
    results = await grocery_search(store_id, query, limit)
    if not results:
        return f"Não encontrei '{query}' na mercearia {store_id}."
    lines = [_warning_line()] if _warning_line() else []
    lines.append(f"Resultados para '{query}' na mercearia {store_id} ({len(results)}):")
    for p in results:
        lines.append(f"- {p.get('name')}: {_fmt_price(p.get('price'))}")
    return "\n".join(lines)


@mcp.tool()
async def tupuca_delivery_estimate(
    address: str,
    restaurant_id: Optional[str] = None,
    store_id: Optional[str] = None,
) -> str:
    """Estima tempo e taxa de entrega para um endereço, a partir de um restaurante ou mercearia."""
    if not (restaurant_id or store_id):
        raise ValueError("Indica restaurant_id ou store_id.")
    result = await delivery_estimate(address, restaurant_id, store_id)
    lines = [_warning_line()] if _warning_line() else []
    lines.append(f"Entrega para '{address}':")
    lines.append(f"- Tempo estimado: {result.get('eta_min', 'n/d')} min")
    lines.append(f"- Taxa: {_fmt_price(result.get('fee_kz', 0))}")
    lines.append(f"- Distância: {result.get('distance_km', 'n/d')} km")
    return "\n".join(lines)


if __name__ == "__main__":
    mcp.run()
