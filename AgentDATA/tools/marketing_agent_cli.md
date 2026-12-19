# Registro de CLI tool

## Metadata

- Nome: `marketing-agent`
- Registo de `2026-11-09T18:00:00+00:00`, revisto em 19 de dezembro de 2026.
- Status: `disponivel`
- Runtime: Python 3.12 (entry point `marketing_agent.cli:main`, instalado com `uv sync`)
- Origem: este repositorio (`src/marketing_agent/cli.py`)
- Dono operacional: responsavel pelo projeto

## Objetivo

Administrar a marca, preços, reservas, migrações, painel, fila de trabalhos e comparação cega.

## Quando usar

Preparar uma instalação local e operar o painel e o worker. A aprovação do plano
enfileira os pacotes de texto e imagem. A publicação externa está prevista para a v3.

## Quando nao usar

Nao usar `dev-proxy` fora de uma maquina pessoal: quem alcanca a porta age como o login configurado.

## Comando

```bash
uv run marketing-agent --help
```

## Subcomandos

| Subcomando | Objetivo | Exemplo |
| --- | --- | --- |
| `create-brand NOME` | Cria a marca (idempotente por nome) e imprime o id | `marketing-agent create-brand "Padaria"` |
| `sync-prices [--file P ...]` | Sincroniza precos de modelos | `marketing-agent sync-prices --file config/model_prices.yaml` |
| `recover-reservations [--older-than-minutes N]` | Marca reservas abertas antigas como `unknown_outcome`; N abaixo do minimo seguro e recusado (saida 2) e, omitido, usa o minimo: 8 min com `LLM_TIME_MULTIPLIER=1`, 35 min com 5 (= `worker_stale_after` arredondado para cima) | `marketing-agent recover-reservations --older-than-minutes 10` (so com multiplicador 1) |
| `migrate` | Alembic `upgrade head` | `marketing-agent migrate` |
| `serve [--host HOST] [--port PORT] [--allow-non-loopback]` | Serve o painel com `proxy_headers=False` | `marketing-agent serve` |
| `worker` | Gera texto e imagem, revê imagens carregadas e processa pares de avaliação. Um trabalho de cada vez, um worker por base | `marketing-agent worker` |
| `eval run --set NOME [--yes]` | Mostra pacotes, teto e referencia mensal; confirma e cria a corrida com jobs de menor prioridade | `marketing-agent eval run --set briefs_v1` |
| `eval report RUN_ID` | Exporta relatorio revelado para AgentDATA/docs, sem sobrescrever ficheiros | `marketing-agent eval report ID` |
| `dev-proxy --login L [--name N --listen H:P --upstream H:P]` | Proxy local de desenvolvimento que injeta a identidade | `marketing-agent dev-proxy --login dono@local` |

## Entradas

`eval run` pede `sim` num TTY; fora de um terminal exige `--yes` (sem ele sai com 2, sem criar
jobs). Mostra o teto em USD sem arredondar a centimos. O conjunto fica em `EVALS_DIR`
e exige perfil, estrategia, kit e referencias validas.
`eval report` sai com 2 antes da revelacao ou para uma corrida de outra marca. O ficheiro leva
timestamp e conjunto no nome. Inclui as notas, as limitações e a decisão sobre cada papel.
Verifique se as notas podem ser partilhadas antes de divulgar o relatorio. Os minutos de
edicao conservam as categorias (0, 1, 2–5, mais de 5), sem inventar medias para intervalos abertos.
O worker executa os dois percursos; avaliacoes escrevem apenas tabelas de avaliacao, media e
contabilidade, sem publicacoes semanais. Os custos somam todas as tentativas de cada item.
O arranque e as iteracoes ociosas do worker reconciliam itens com jobs mortos.

Argumentos acima e a configuracao de `Settings` (`.env` e variaveis de ambiente). Segredos so em
ficheiros apontados por `*_FILE`.

## Saidas

stdout: dados (id da marca, contagens). stderr: avisos e erros de uma linha (no `worker`, tambem as
linhas de log com ids de job e nomes de classe de erro, nunca texto de legendas, prompts ou modelo).
Saida 0 ok, 2 uso ou configuracao invalida, 1 erro inesperado. O `worker` sai com 0 em
`SIGINT`/`SIGTERM`, sem traceback; com 2 e mensagem fixa se ja existe outro worker na base
(`ja existe um worker a correr nesta base de dados`) ou se perde a ligacao que guarda o lock
(`a ligacao que guarda o lock do worker perdeu-se: ...`).

## Efeitos colaterais

Escreve na base de `DATABASE_URL` (marca, precos, reservas, esquema); `serve` e `dev-proxy` abrem
portas em loopback por omissão. O arranque do painel marca reservas antigas como `unknown_outcome`. O `worker`
grava `post_revision`, `agent_run` e custos. Toma, antes de tudo, um lock de sessao do Postgres
(`pg_try_advisory_lock`, chave `WORKER_LOCK_KEY` em `jobs/singleton.py`) numa ligacao dedicada em
autocommit, aberta durante toda a vida do processo: so existe um worker por base de dados (os
locks consultivos sao por base) e o painel nunca o toma. Com o lock, ao arrancar devolve a
`queued` TODOS os jobs `running` (sao orfaos de um worker morto), mantendo `attempts`; os que
esgotaram as 3 tentativas passam a `dead` e o post `drafting` recebe `last_error` fixo; so
depois recupera as leases vencidas dos outros tipos e marca como `unknown_outcome` as reservas
abertas ha mais do que `worker_stale_after()` (480 s com `LLM_TIME_MULTIPLIER=1`, 2100 s com 5).
As reservas do worker morto NAO sao libertadas no arranque: continuam a contar (a quota de
imagens deriva da base) ate ao limiar. O worker verifica a ligacao do lock (`SELECT 1`) antes de
cada reclamacao, em cada iteracao ociosa e (via `abort_check` do motor) antes de cada chamada de texto ou de imagem; se se perder, nenhuma chamada paga nova sai (a que esta em voo acaba, as escritas sao rejeitadas pela lease) e o worker sai com 2. Os jobs orfaos recolocados no arranque so sao reclamaveis apos a graca (243 s com m=1, 663 s com m=5). Um job em curso
termina antes de o worker sair (lease do job: 6360 s com multiplicador 1, 18600 s com 5; o motor
so verifica a duracao antes de cada passo, por isso uma chamada pode exceder o `max_duration_s`).
O arranque do painel e do worker regista (INFO) `LLM_TIME_MULTIPLIER`, a lease e o limiar das
reservas: ambos tem de usar o mesmo valor. O `dev-proxy` le o multiplicador do `.env`.

## Dependencias

Postgres 17 (`compose.dev.yaml`), uv, Ollama ou chaves de API conforme `ROLE_ROUTES`.

## Variaveis de ambiente

```text
DATABASE_URL=
ROLE_ROUTES=  # o worker exige rotas copywriter, designer e revisor (fornecedor fake recusado)
LLM_TIME_MULTIPLIER=  # 1 a 10, igual no painel, no worker e no dev-proxy
PANEL_CSRF_SECRET_FILE=
PANEL_ALLOWED_LOGINS=
```

Remover `FORWARDED_ALLOW_IPS` do ambiente do processo. O comando `serve` recusa
a variável mesmo que tenha um valor vazio.

## Exemplos

Ver `README.md`, secao "Correr localmente".

## Validacao

Antes de executar os testes, preparar a base descartável e definir `TEST_DATABASE_URL`
conforme o [README](../../README.md). As fixtures recriam o esquema da base de teste.

```bash
uv run marketing-agent --help
uv run pytest tests/test_cli.py tests/test_dev_proxy.py tests/jobs/test_worker.py tests/evals/test_cli_eval.py
```

## Riscos e limites

Antes de arrancar o `worker` desta versao, parar qualquer worker antigo (sem lock). O `DATABASE_URL` do
worker tem de ser ligacao direta ou em modo de sessao (nao pgbouncer em modo de transacao): o lock e
de sessao.

`serve` recusa `FORWARDED_ALLOW_IPS` definido. Para escutar fora de loopback, requer
`--allow-non-loopback` e deve ficar atrás do proxy confiável. O `dev-proxy` só escuta
em loopback e injeta a identidade de desenvolvimento. O `worker` gasta orçamento e corre um só job
de cada vez: um segundo `worker` sobre a mesma base e recusado pelo lock.

## Documentacao relacionada

`README.md`, `src/marketing_agent/panel/auth.py`.
