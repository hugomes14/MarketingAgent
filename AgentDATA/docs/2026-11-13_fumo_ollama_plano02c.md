# Ensaio histórico de comparação cega com Ollama

- Data: 2026-11-13, Europe/Lisbon.
- Cenario: padaria sintetica do script; **nao e a avaliacao humana dos oito briefs**.
- Resultado: **OK**, saida 0; corrida `ready`, dois pacotes `succeeded`, ambos com imagem.
- Modelos locais: `marketing-qwen2.5-14b:8k` (Diretor/criacao) e
  `marketing-qwen2.5vl-7b:8k` (Revisor com visao); contexto observado 8192.
- Fundos simulados, sem rota paga; custo registado 0 USD. Nenhuma API paga contactada.
- Base `marketing_agent_smoke_<aleatorio>` no Postgres de teste 5543, criada e apagada pelo
  script. Nenhum dado da base de desenvolvimento alterado.

## Repetir o ensaio

Confirmar as variantes locais e a ligação ao servidor conforme o [guia de execução](../tools/smoke_ollama.md).
O exemplo usa o endereço local do Ollama e o servidor de teste predefinido do projeto.

```bash
uv run python scripts/smoke_ollama.py --eval-only --time-multiplier 5 \
  --model marketing-qwen2.5-14b:8k --reviewer-model marketing-qwen2.5vl-7b:8k
```

## Resultado medido

| Passo | Tempo |
| --- | ---: |
| Entrevista, seis respostas | 677,8 s |
| Perfil | 259,2 s |
| Diagnostico | 409,7 s |
| Estrategia, tres propostas | 294,7 s |
| Biblioteca e kit | 0,1 s |
| Par de avaliacao 2C | 913,5 s |
| Total | 2555,0 s (42 min 35 s) |

| Percurso | Estado | Imagem | Verificacao visual | Latencia do produtor | Voltas | Invalidas | Custo |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| Simples | succeeded | sim | sem Revisor | 223205 ms | 0 | 0 | 0 USD |
| Especializado | succeeded | sim | sim | 681082 ms | 2 | 0 | 0 USD |

- Saidas invalidas: nenhuma.
- Execucoes: Diretor 10, Copywriter 2, Designer 3, Revisor 3, Simples 1; todas `succeeded`.
- `cost_entry`: 21, todos a precos locais zero.
- Posts e revisoes semanais: 0/0 (consulta de isolamento durante a avaliacao); lote final vazio.
- `/api/ps` final: `marketing-qwen2.5vl-7b:8k`, contexto 8192.

## Alcance da evidencia

Este ensaio de novembro exercitou os dois produtores, fila, contexto fixado, composição
e persistência numa base descartável. Um par sintético não mede a qualidade editorial
nem o custo de fornecedores pagos. Consultar a [validação posterior](2026-12-14_fecho_tecnico_plano_02.md)
para a cobertura automatizada e o protocolo de avaliação humana.
