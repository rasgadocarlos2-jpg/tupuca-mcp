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
    restaurant_hours,
    search_dish,
    compare_dish,
    list_pharmacies,
    find_medicine,
    list_grocery_stores,
    grocery_search,
    delivery_estimate,
    list_promotions,
    list_payment_methods,
    lookup_dish,
    CLIENT_MODE,
)
import storage

mcp = FastMCP("tupuca")

DEFAULT_LAT = float(os.getenv("TUPUCA_DEFAULT_LAT", "-8.914876"))
DEFAULT_LNG = float(os.getenv("TUPUCA_DEFAULT_LNG", "13.203437"))


def _warning_line() -> str:
    if CLIENT_MODE == "mock":
        return "AVISO Modo MOCK: dados ilustrativos. Aguarda autorização oficial da Tupuca para dados reais."
    return ""


def _fmt_price(kz) -> str:
    try:
        return f"{int(float(kz)):,} Kz".replace(",", ".")
    except Exception:
        return f"{kz} Kz"


def _prefix(lines: list[str]) -> list[str]:
    w = _warning_line()
    return ([w] + lines) if w else lines


# ====================================================================
# DESCOBERTA
# ====================================================================

@mcp.tool()
async def tupuca_list_restaurants(
    latitude: float = DEFAULT_LAT,
    longitude: float = DEFAULT_LNG,
    cuisine: Optional[str] = None,
    dietary: Optional[str] = None,
    open_now: bool = False,
    limit: int = 20,
) -> str:
    """Lista restaurantes Tupuca+ próximos, com filtros de cozinha, dieta ('vegetariano','sem_gluten','halal') e horário."""
    results = await list_restaurants(latitude, longitude, cuisine, limit, dietary, open_now)
    if not results:
        return "Nenhum restaurante encontrado com estes filtros."
    lines = [f"Restaurantes Tupuca+ ({len(results)}):"]
    for r in results:
        rating = f" {r.get('rating'):.1f}*" if r.get("rating") else ""
        eta = f" ~{r.get('eta_min')}min" if r.get("eta_min") else ""
        fee = f" entrega {_fmt_price(r.get('delivery_fee'))}" if r.get("delivery_fee") is not None else ""
        lines.append(f"- {r.get('name')} ({r.get('cuisine')}){rating}{eta}{fee} (id: {r.get('id')})")
    return "\n".join(_prefix(lines))


@mcp.tool()
async def tupuca_restaurant_menu(restaurant_id: str, max_items: int = 30) -> str:
    """Carta completa de um restaurante: id, nome, preço, categoria, disponibilidade."""
    items = await restaurant_menu(restaurant_id, max_items)
    if not items:
        return f"Não encontrei a carta do restaurante {restaurant_id}."
    lines = [f"Carta ({len(items)} pratos):"]
    for item in items:
        stock = "" if item.get("available", True) else " [esgotado]"
        lines.append(f"- [{item.get('id')}] {item.get('name')} ({item.get('category') or 'n/d'}): {_fmt_price(item.get('price'))}{stock}")
    return "\n".join(_prefix(lines))


@mcp.tool()
async def tupuca_restaurant_hours(restaurant_id: str) -> str:
    """Horário do restaurante e se está aberto agora."""
    data = await restaurant_hours(restaurant_id)
    if not data:
        return f"Restaurante {restaurant_id} não encontrado."
    status = "ABERTO" if data["is_open_now"] else "FECHADO"
    lines = [f"{data['name']}: {data['open']} - {data['close']} ({status} agora)"]
    return "\n".join(_prefix(lines))


@mcp.tool()
async def tupuca_search_dish(
    query: str,
    max_price_kz: Optional[float] = None,
    dietary: Optional[str] = None,
    radius_km: float = 5.0,
    limit: int = 10,
) -> str:
    """Procura um prato ('mufete','funge','pizza') em todos os restaurantes, com filtros de preço e dieta."""
    if len(query.strip()) < 2:
        raise ValueError("A pesquisa precisa de pelo menos 2 caracteres.")
    results = await search_dish(query, max_price_kz, radius_km, limit, dietary)
    if not results:
        return f"Não encontrei '{query}' com estes filtros."
    lines = [f"Resultados para '{query}' ({len(results)}):"]
    for r in results:
        lines.append(f"- [{r.get('dish_id')}] {r.get('dish_name')} em {r.get('restaurant_name')}: {_fmt_price(r.get('price'))} | ~{r.get('eta_min')}min")
    return "\n".join(_prefix(lines))


@mcp.tool()
async def tupuca_compare_dish(dish_name: str, radius_km: float = 5.0) -> str:
    """Compara o mesmo prato em vários restaurantes: preço, tempo de entrega, rating."""
    results = await compare_dish(dish_name, radius_km)
    if not results:
        return f"Não há dados suficientes para comparar '{dish_name}'."
    lines = [f"Comparação de '{dish_name}' ({len(results)} ofertas):"]
    for r in sorted(results, key=lambda x: x.get("price", 1e9)):
        rating = f" {r.get('rating'):.1f}*" if r.get("rating") else ""
        lines.append(f"- {r.get('restaurant_name')}{rating}: {_fmt_price(r.get('price'))} | ~{r.get('eta_min')}min")
    return "\n".join(_prefix(lines))


# ====================================================================
# FARMÁCIAS E MERCEARIAS
# ====================================================================

@mcp.tool()
async def tupuca_list_pharmacies(
    latitude: float = DEFAULT_LAT,
    longitude: float = DEFAULT_LNG,
    open_24h: bool = False,
    limit: int = 10,
) -> str:
    """Lista farmácias Tupuca+, com opção de filtrar só as 24h."""
    results = await list_pharmacies(latitude, longitude, open_24h, limit)
    if not results:
        return "Nenhuma farmácia encontrada."
    lines = [f"Farmácias {'(24h)' if open_24h else ''} ({len(results)}):"]
    for p in results:
        lines.append(f"- {p.get('name')} (id: {p.get('id')}) - {p.get('address') or 'n/d'}" + (" 24h" if p.get("is_24h") else ""))
    return "\n".join(_prefix(lines))


@mcp.tool()
async def tupuca_find_medicine(name: str, require_24h: bool = False) -> str:
    """Procura medicamento nas farmácias Tupuca+: quais o têm, preço, se precisa de receita."""
    if len(name.strip()) < 2:
        raise ValueError("Indica o nome do medicamento (mínimo 2 caracteres).")
    results = await find_medicine(name, require_24h)
    if not results:
        return f"Não encontrei '{name}' nas farmácias Tupuca+."
    lines = [f"'{name}' disponível em {len(results)} farmácia(s):"]
    for r in sorted(results, key=lambda x: x.get("price", 1e9)):
        rx = " [receita obrigatória]" if r.get("requires_prescription") else ""
        h24 = " 24h" if r.get("is_24h") else ""
        lines.append(f"- {r.get('pharmacy_name')}{h24}: {_fmt_price(r.get('price'))}{rx}")
    return "\n".join(_prefix(lines))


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
    lines = [f"Mercearias Tupuca+ ({len(results)}):"]
    for g in results:
        lines.append(f"- {g.get('name')} (id: {g.get('id')}) - {g.get('type')}")
    return "\n".join(_prefix(lines))


@mcp.tool()
async def tupuca_grocery_search(store_id: str, query: str, limit: int = 20) -> str:
    """Procura produtos dentro de uma mercearia Tupuca+ por nome."""
    results = await grocery_search(store_id, query, limit)
    if not results:
        return f"Não encontrei '{query}' na mercearia {store_id}."
    lines = [f"Resultados para '{query}' na mercearia {store_id} ({len(results)}):"]
    for p in results:
        lines.append(f"- {p.get('name')}: {_fmt_price(p.get('price'))}")
    return "\n".join(_prefix(lines))


# ====================================================================
# ENTREGA / PAGAMENTO / PROMOÇÕES
# ====================================================================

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
    lines = [
        f"Entrega para '{address}':",
        f"- Tempo estimado: {result.get('eta_min')} min",
        f"- Taxa: {_fmt_price(result.get('fee_kz', 0))}",
        f"- Distância: {result.get('distance_km')} km",
    ]
    return "\n".join(_prefix(lines))


@mcp.tool()
async def tupuca_list_promotions(restaurant_id: Optional[str] = None) -> str:
    """Lista promoções e cupões activos; opcionalmente filtra por restaurante."""
    results = await list_promotions(restaurant_id)
    if not results:
        return "Sem promoções activas no momento."
    lines = [f"Promoções activas ({len(results)}):"]
    for p in results:
        scope = f" (apenas {p['restaurant_id']})" if p.get("restaurant_id") else ""
        mino = f" min. {_fmt_price(p['min_order_kz'])}" if p.get("min_order_kz") else ""
        lines.append(f"- [{p['code']}] {p['title']}{scope}{mino} ate {p['valid_until']}")
    return "\n".join(_prefix(lines))


@mcp.tool()
async def tupuca_list_payment_methods() -> str:
    """Métodos de pagamento disponíveis (Multicaixa Express, dinheiro, cartão, Unitel Money)."""
    results = await list_payment_methods()
    lines = [f"Métodos de pagamento ({len(results)}):"]
    for m in results:
        d = " (predefinido)" if m.get("default") else ""
        lines.append(f"- {m['name']} [{m['type']}]{d}")
    return "\n".join(_prefix(lines))


# ====================================================================
# CARRINHO
# ====================================================================

@mcp.tool()
async def tupuca_cart_add(dish_id: str, qty: int = 1, notes: Optional[str] = None) -> str:
    """Adiciona um prato ao carrinho (usa dish_id de tupuca_search_dish ou tupuca_restaurant_menu)."""
    if qty < 1:
        raise ValueError("Quantidade tem de ser >= 1.")
    dish = lookup_dish(dish_id)
    if not dish:
        return f"Prato {dish_id} não encontrado. Usa tupuca_restaurant_menu para ver ids."
    cart = storage.cart_add(dish["name"], dish["price"], qty, restaurant_id=dish["restaurant_id"], notes=notes)
    return f"Adicionado: {qty}x {dish['name']}. Carrinho: {cart['item_count']} item(s), total {_fmt_price(cart['total_kz'])}."


@mcp.tool()
async def tupuca_cart_view() -> str:
    """Mostra o carrinho actual com itens, quantidades, subtotal."""
    cart = storage.cart_view()
    if not cart["items"]:
        return "Carrinho vazio."
    lines = [f"Carrinho ({cart['item_count']} item(s)):"]
    for i, it in enumerate(cart["items"]):
        note = f" [{it.get('notes')}]" if it.get("notes") else ""
        lines.append(f"  {i}: {it['qty']}x {it['name']} - {_fmt_price(it['price'])}/un{note}")
    lines.append(f"Subtotal: {_fmt_price(cart['total_kz'])}")
    if cart.get("restaurant_id"):
        lines.append(f"Restaurante: {cart['restaurant_id']}")
    return "\n".join(_prefix(lines))


@mcp.tool()
async def tupuca_cart_remove(index: int) -> str:
    """Remove um item do carrinho pelo índice (0, 1, 2...) visto em tupuca_cart_view."""
    cart = storage.cart_remove(index)
    return f"Item removido. Carrinho: {cart['item_count']} item(s), total {_fmt_price(cart['total_kz'])}."


@mcp.tool()
async def tupuca_cart_clear() -> str:
    """Esvazia o carrinho."""
    storage.cart_clear()
    return "Carrinho esvaziado."


# ====================================================================
# ENCOMENDAS
# ====================================================================

@mcp.tool()
async def tupuca_place_order(
    address: str,
    payment_method: str = "Multicaixa Express",
    scheduled_for: Optional[str] = None,
) -> str:
    """Finaliza a encomenda com os itens do carrinho. Se 'scheduled_for' (ex. '2026-11-28 12:30') for dado, agenda."""
    order = storage.place_order(address, payment_method, scheduled_for)
    lines = [
        f"Encomenda {order['id']} criada ({order['status']}).",
        f"- Itens: {len(order['items'])}",
        f"- Subtotal: {_fmt_price(order['subtotal_kz'])}",
        f"- Taxa entrega: {_fmt_price(order['delivery_fee_kz'])}",
        f"- Total: {_fmt_price(order['total_kz'])}",
        f"- Endereço: {address}",
        f"- Pagamento: {payment_method}",
    ]
    if scheduled_for:
        lines.append(f"- Agendada para: {scheduled_for}")
    else:
        lines.append(f"- ETA: {order.get('eta_min')} min")
    return "\n".join(_prefix(lines))


@mcp.tool()
async def tupuca_order_status(order_id: str) -> str:
    """Estado actual de uma encomenda (a_preparar, a_caminho, entregue, agendado) e localização do estafeta."""
    o = storage.order_status(order_id)
    if not o:
        return f"Encomenda {order_id} não encontrada."
    lines = [
        f"Encomenda {o['id']}: {o['status'].upper()}",
        f"- Total: {_fmt_price(o['total_kz'])}",
        f"- Endereço: {o['address']}",
    ]
    if o.get("courier"):
        c = o["courier"]
        lines.append(f"- Estafeta: {c['name']} ({c['phone']}) lat={c['lat']}, lng={c['lng']}")
    if o.get("scheduled_for"):
        lines.append(f"- Agendada: {o['scheduled_for']}")
    return "\n".join(_prefix(lines))


@mcp.tool()
async def tupuca_order_history(limit: int = 10) -> str:
    """Histórico das últimas encomendas, da mais recente para a mais antiga."""
    orders = storage.order_history(limit)
    if not orders:
        return "Sem encomendas no histórico."
    lines = [f"Histórico ({len(orders)} encomenda(s)):"]
    for o in orders:
        lines.append(f"- {o['id']} [{o['status']}] {len(o['items'])} itens - {_fmt_price(o['total_kz'])} - {o['address']}")
    return "\n".join(_prefix(lines))


@mcp.tool()
async def tupuca_reorder(order_id: str) -> str:
    """Repete uma encomenda antiga: copia os itens para o carrinho (ainda não encomenda)."""
    cart = storage.reorder(order_id)
    return f"Carrinho preenchido a partir de {order_id}: {cart['item_count']} item(s), total {_fmt_price(cart['total_kz'])}. Usa tupuca_place_order para fechar."


@mcp.tool()
async def tupuca_rate_order(order_id: str, stars: int, comment: Optional[str] = None) -> str:
    """Avalia uma encomenda entregue (1 a 5 estrelas) com comentário opcional."""
    r = storage.rate_order(order_id, stars, comment)
    return f"Avaliação registada: {r['stars']}* para {r['order_id']}" + (f" ('{comment}')" if comment else "")


# ====================================================================
# FAVORITOS
# ====================================================================

@mcp.tool()
async def tupuca_favorites_add(kind: str, identifier: str, label: Optional[str] = None) -> str:
    """Marca como favorito ('restaurants', 'dishes' ou 'pharmacies'). identifier = id do item."""
    bucket = storage.favorites_add(kind, identifier, label)
    return f"Adicionado aos favoritos ({kind}). Total agora: {len(bucket)}."


@mcp.tool()
async def tupuca_favorites_list(kind: Optional[str] = None) -> str:
    """Lista favoritos. Se 'kind' for dado ('restaurants','dishes','pharmacies'), filtra por categoria."""
    data = storage.favorites_list(kind)
    lines = []
    for k, items in data.items():
        if not items:
            continue
        lines.append(f"{k} ({len(items)}):")
        for f in items:
            lines.append(f"  - {f['label']} (id: {f['id']})")
    return "\n".join(_prefix(lines)) if lines else "Sem favoritos."


@mcp.tool()
async def tupuca_favorites_remove(kind: str, identifier: str) -> str:
    """Remove um item dos favoritos."""
    bucket = storage.favorites_remove(kind, identifier)
    return f"Removido. Favoritos restantes em {kind}: {len(bucket)}."


if __name__ == "__main__":
    mcp.run()
