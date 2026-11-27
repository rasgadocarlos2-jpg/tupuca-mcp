# tupuca-mcp

[![MCP](https://img.shields.io/badge/MCP-compatible-5A67D8?logo=anthropic&logoColor=white)](https://modelcontextprotocol.io)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Status](https://img.shields.io/badge/status-scaffold-orange)]()
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![tupuca-mcp MCP server](https://glama.ai/mcp/servers/rasgadocarlos2-jpg/tupuca-mcp/badges/score.svg)](https://glama.ai/mcp/servers/rasgadocarlos2-jpg/tupuca-mcp)

Servidor MCP (Model Context Protocol) **scaffold** para a **Tupuca+** (super-app angolana de delivery: restaurantes, mercearias, farmácias).

> **Importante:** este repositório ainda não está ligado à API oficial da Tupuca. As ferramentas estão todas definidas com contratos claros, mas por omissão correm em modo **MOCK** (dados de exemplo). Objectivo: estar pronto a ligar à API oficial assim que houver autorização da Tupuca+.

## O que está feito

**21 ferramentas MCP** com contratos estáveis, cobrindo descoberta, carrinho, encomendas, favoritos e promoções:

### Descoberta
| Ferramenta | Função |
|---|---|
| `tupuca_list_restaurants` | Restaurantes por proximidade, filtros de cozinha, dieta, horário |
| `tupuca_restaurant_menu` | Carta completa de um restaurante (com ids por prato) |
| `tupuca_restaurant_hours` | Horário e se está aberto agora |
| `tupuca_search_dish` | Procura prato (ex. "mufete") com filtros de preço e dieta |
| `tupuca_compare_dish` | Compara o mesmo prato em vários restaurantes |

### Farmácias e mercearias
| Ferramenta | Função |
|---|---|
| `tupuca_list_pharmacies` | Farmácias próximas, filtro 24h |
| `tupuca_find_medicine` | Procura medicamento, preço, se precisa de receita |
| `tupuca_list_grocery_stores` | Mercearias e supermercados |
| `tupuca_grocery_search` | Procura produto numa mercearia |

### Entrega, pagamento, promoções
| Ferramenta | Função |
|---|---|
| `tupuca_delivery_estimate` | Tempo e taxa de entrega estimados |
| `tupuca_list_promotions` | Cupões activos (opcional: por restaurante) |
| `tupuca_list_payment_methods` | Multicaixa Express, Unitel Money, cartão, dinheiro |

### Carrinho
| Ferramenta | Função |
|---|---|
| `tupuca_cart_add` | Adiciona prato ao carrinho (qty + notas) |
| `tupuca_cart_view` | Vê carrinho e subtotal |
| `tupuca_cart_remove` | Remove item pelo índice |
| `tupuca_cart_clear` | Esvazia carrinho |

### Encomendas
| Ferramenta | Função |
|---|---|
| `tupuca_place_order` | Fecha encomenda (com opção de agendar) |
| `tupuca_order_status` | Estado + localização do estafeta |
| `tupuca_order_history` | Últimas encomendas |
| `tupuca_reorder` | Repete uma encomenda antiga para o carrinho |
| `tupuca_rate_order` | Avalia encomenda entregue (1-5 estrelas) |

### Favoritos
| Ferramenta | Função |
|---|---|
| `tupuca_favorites_add` | Marca restaurante / prato / farmácia favorito |
| `tupuca_favorites_list` | Lista favoritos por categoria |
| `tupuca_favorites_remove` | Remove favorito |

Casos de uso práticos:

> "procura o restaurante com entrega mais rápida que serve mufete abaixo de 8000 Kz"
>
> "compara preços do paracetamol nas farmácias 24h"
>
> "adiciona 2 pizzas margherita ao carrinho e encomenda para Talatona"
>
> "repete a minha última encomenda e agenda para amanhã às 12h30"
>
> "mostra promoções activas e aplica a maior se valer para a Mãe África"

## Persistência local

Carrinho, encomendas, favoritos e avaliações são guardados em `~/.tupuca-mcp/state.json`. No modo OFFICIAL este armazenamento é substituído por chamadas à API Tupuca.

## Para a Tupuca+

Este projecto é um **convite à colaboração oficial**. O que proponho:

1. A Tupuca+ concede acesso de leitura e escrita (API key sandbox ou endpoints documentados) para: restaurantes, cartas, carrinho, encomendas, pagamentos, estimativas.
2. Eu (Carlos Rasgado) implemento a ligação em `tupuca_client.py`, open source, sob a vossa alçada e com a vossa marca.
3. Zero custo para a Tupuca. Os utilizadores finais (Claude Desktop, Cursor, ChatGPT Pro) instalam, autenticam-se com uma chave Tupuca e passam a encomendar via linguagem natural.

Contacto: **rasgadocarlos2@gmail.com** · LinkedIn: [carlos-rasgado-a97428389](https://www.linkedin.com/in/carlos-rasgado-a97428389/)

Referência de implementação: [angomart-mcp](https://github.com/rasgadocarlos2-jpg/angomart-mcp) (415 produtos indexados, 15 ferramentas, pronto para Claude Desktop).

## Instalação (modo mock)

```bash
git clone https://github.com/rasgadocarlos2-jpg/tupuca-mcp.git
cd tupuca-mcp
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e .
```

Configuração para Claude Desktop (`claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "tupuca": {
      "command": "python",
      "args": ["/caminho/completo/para/tupuca-mcp/server.py"]
    }
  }
}
```

## Modos

| Modo | Env var | O que faz |
|---|---|---|
| **MOCK** (default) | `TUPUCA_MODE=mock` | Dados de exemplo em `tupuca_client.py`. Útil para dev/demo. |
| **OFFICIAL** | `TUPUCA_MODE=official` + `TUPUCA_API_KEY` | Pendente. Requer autorização da Tupuca+. |

## Roadmap

- [x] Scaffold com 21 tools + modo mock
- [x] Carrinho + encomendas + favoritos + promoções + agendamento
- [ ] Autorização oficial da Tupuca+
- [ ] Implementação real em `tupuca_client.py` (restaurantes, cartas, farmácias, mercearias, encomendas)
- [ ] Testes de integração contra sandbox oficial
- [ ] Rastreamento de estafeta em tempo real via WebSocket
- [ ] Multi-vendor: comparar o mesmo produto entre Tupuca+, Kibabo e AngoMart

## Licença

MIT. Não-oficial. Independente da Tupuca+ até haver colaboração formal. Vê [LICENSE](LICENSE).
