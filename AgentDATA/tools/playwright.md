# Playwright e Chromium

Dependência de desenvolvimento definida em [pyproject.toml](../../pyproject.toml).
Os testes usam um servidor em loopback, identidade sintética, modelos simulados e um
browser real. Cobrem o painel, oficina 2D e 3D, lote semanal e comparação cega.

## Instalar e validar

```bash
uv sync
uv run python -m playwright --help
uv run python -m playwright install chromium
```

Em Linux, se faltarem bibliotecas, verificar as dependências do Chromium com `ldd`.
Com as permissões adequadas, usar `uv run python -m playwright install-deps chromium`.
Numa instalação sem privilégios pode usar bibliotecas locais compatíveis com o sistema,
extraídas para `var/browser-deps/`. Para a disposição x86-64 usada em Ubuntu, por exemplo,
definir `LD_LIBRARY_PATH="$PWD/var/browser-deps/usr/lib/x86_64-linux-gnu"` no processo
de teste. Ajustar o caminho à distribuição e à arquitetura.

## Executar

Preparar o PostgreSQL de teste e exportar `TEST_DATABASE_URL` na shell conforme o
[README](../../README.md). Os testes recriam tabelas. Executar em sequência, sem outro
pytest sobre a mesma base.

```bash
uv run pytest tests/browser -m e2e_browser -q -p no:randomly
uv run pytest tests/e2e -m browser -q
```

Os marcadores `browser`, `e2e_browser` e `live` estão excluídos da suite normal.
O pytest devolve zero quando os testes passam. Noutro caso consultar o relatório,
incluindo erros JavaScript, bloqueios da CSP e falhas de configuração do browser.

O Chromium e a cache ocupam disco. O WebGL por software serve para regressões funcionais.
Medir o desempenho nos [dispositivos reais](../Knowledge/2026-11-14T11-40-00+00-00_oficina_medidas_desempenho.md)
e avaliar a qualidade dos modelos separadamente.
