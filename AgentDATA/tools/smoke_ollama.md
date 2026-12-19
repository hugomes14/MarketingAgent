# Ensaio local com Ollama

[`scripts/smoke_ollama.py`](../../scripts/smoke_ollama.py) está disponível no projeto
para testar a integração com modelos reais. Requer Python 3.12, uv, um servidor PostgreSQL
de teste e os modelos já instalados no Ollama. O script não lê o `.env` nem descarrega
modelos. Usa fundos simulados. A configuração de desenvolvimento está no
[README](../../README.md).

## Percursos

```bash
uv run python scripts/smoke_ollama.py --help
uv run python scripts/smoke_ollama.py --posts 3 --time-multiplier 5
uv run python scripts/smoke_ollama.py --eval-only --time-multiplier 5
```

Ambos percorrem entrevista, perfil, diagnóstico, estratégia, biblioteca e kit.
O ensaio semanal acrescenta um preço, cria o plano, processa a fila de texto e imagem
e verifica o lote. O modo `--eval-only` compara um pacote simples com um especializado.
Não cria publicações semanais, julgamentos ou decisões do responsável.

## Entradas

| Opção | Valor por omissão e efeito |
| --- | --- |
| `--posts N` | 3, entre 1 e 14 para o plano semanal |
| `--model` | `MODEL` ou `qwen2.5:14b` para Diretor e criação |
| `--reviewer-model` | `REVIEWER_MODEL` ou `qwen2.5vl:7b` para revisão visual |
| `--photo` | `PHOTO` ou fotografia sintética |
| `--time-multiplier N` | 1, entre 1 e 10. Ajusta os tempos de espera |
| `--ollama-url` | `http://127.0.0.1:11434`, sem `/v1` |
| `--server-url` | Servidor de teste local na porta 5433 para a base descartável |
| `--database-url` | Base existente dedicada, com nome iniciado por `marketing_agent_smoke_` |

Por omissão, o script cria, migra e elimina uma base descartável. Ao fornecer uma base
existente, o script escreve nela e mantém os dados. Usar exclusivamente uma base de ensaio.
O script rejeita servidores de base de dados fora do loopback, a porta 5434 e as bases
`marketing_agent` e `marketing_agent_test`.

## Resultados e limites

A saída inclui duração, pareceres, violações, voltas, falhas de formato e custos locais.
As chamadas podem ocupar CPU ou GPU durante vários minutos. O script cria uma chave
temporária e usa dados de ensaio. Não demonstra a qualidade editorial ou a faturação real.

| Código | Resultado |
| --- | --- |
| 0 | Lote não vazio com publicações em `in_review`, ou par concluído com duas imagens e revisão visual do especializado |
| 1 | Falha de um passo ou do resultado esperado |
| 2 | Argumentos inválidos, incluindo base recusada |
| 3 | Ollama indisponível ou modelo ausente |

Para executar `uv run pytest tests/test_smoke_ollama.py`, preparar a base de testes
exclusiva e exportar `TEST_DATABASE_URL` conforme o [README](../../README.md).
Este módulo inclui testes de integração com PostgreSQL.
Consultar o [ensaio histórico de três publicações](../Knowledge/2026-11-13T13-51-00+00-00_fumo_real_plano02b_percurso_completo_com_imagem.md)
e o [par de comparação](../docs/2026-11-13_fumo_ollama_plano02c.md) antes de repetir
uma medição demorada.
