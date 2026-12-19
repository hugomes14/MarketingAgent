# Ferramentas do repositório

Os comandos abaixo estão definidos nesta versão. Usar Python 3.12 e instalar as
dependências com `uv sync` a partir da raiz. Consultar o registo antes de executar
operações com efeitos na base de dados ou em ficheiros.

| Registo | Consulta de ajuda | Âmbito |
| --- | --- | --- |
| [marketing-agent](marketing_agent_cli.md) | `uv run marketing-agent --help` | Marca, preços, reservas, migrações, painel, worker, comparação cega e proxy de desenvolvimento |
| [Ollama](smoke_ollama.md) | `uv run python scripts/smoke_ollama.py --help` | Lote semanal de texto e imagem ou comparação de dois percursos em base descartável |
| [Playwright](playwright.md) | `uv run python -m playwright --help` | Testes no Chromium da oficina, painel, lote e avaliação |
| [Three.js](vendor_three.md) | `uv run python scripts/vendor_three.py --help` | Importação verificada do subconjunto usado pela oficina |
