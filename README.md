# tupuca-mcp

[![MCP](https://img.shields.io/badge/MCP-compatible-5A67D8?logo=anthropic&logoColor=white)](https://modelcontextprotocol.io)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Status](https://img.shields.io/badge/status-scaffold-orange)]()
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

Servidor MCP (Model Context Protocol) **scaffold** para a **Tupuca+** (super-app angolana de delivery: restaurantes, mercearias, farmácias).

> **Importante:** este repositório ainda não está ligado à API oficial da Tupuca. As ferramentas estão todas definidas com contratos claros, mas por omissão correm em modo **MOCK** (dados de exemplo). Objectivo: estar pronto a ligar à API oficial assim que houver autorização da Tupuca+.

## O que está feito

9 ferramentas MCP com contratos estáveis:

| Ferramenta | Função |
|---|---|
| `tupuca_list_restaurants` | Restaurantes por proximidade, filtro de cozinha |
| `tupuca_restaurant_menu` | Carta completa de um restaurante |
| `tupuca_search_dish` | Procura prato (ex. "mufete") com filtro de preço |
| `tupuca_compare_dish` | Compara o mesmo prato em vários restaurantes |
| `tupuca_list_pharmacies` | Farmácias próximas, filtro 24 h |
| `tupuca_find_medicine` | Procura medicamento, vê preço e se precisa de receita |
| `tupuca_list_grocery_stores` | Mercearias e supermercados |
| `tupuca_grocery_search` | Procura produto numa mercearia |
| `tupuca_delivery_estimate` | Tempo e taxa de entrega estimados |

Casos de uso práticos:

> "procura o restaurante com entrega mais rápida que serve mufete abaixo de 8000 Kz"
>
> "compara preços do paracetamol nas farmácias 24h"
>
> "quanto custa entregar em Talatona a partir da Pizza Pronta?"

## Para a Tupuca+

Este projecto é um **convite à colaboração oficial**. O que proponho:

1. A Tupuca+ concede acesso de leitura (API key sandbox ou endpoints documentados) para: restaurantes, cartas, mercearias, farmácias, estimativas de entrega.
2. Eu (Carlos Rasgado) implemento a ligação em `tupuca_client.py`, open source, sob a vossa alçada e com a vossa marca.
3. Zero custo para a Tupuca. Os utilizadores finais (Claude Desktop, Cursor, ChatGPT Pro) instalam, autenticam-se com uma chave Tupuca e passam a consultar o catálogo via linguagem natural.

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

- [x] Scaffold com 9 tools + modo mock
- [ ] Autorização oficial da Tupuca+
- [ ] Implementação real em `tupuca_client.py` (restaurantes, cartas, farmácias, mercearias)
- [ ] Testes de integração contra sandbox oficial
- [ ] Cache local SQLite (histórico de encomendas, favoritos) — reusar o módulo do `angomart-mcp`
- [ ] Multi-vendor: comparar o mesmo produto entre Tupuca+, Kibabo e AngoMart

## Licença

MIT. Não-oficial. Independente da Tupuca+ até haver colaboração formal. Vê [LICENSE](LICENSE).
