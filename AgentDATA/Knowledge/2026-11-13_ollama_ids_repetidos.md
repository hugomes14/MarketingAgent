# Identificadores de chamadas e acerto de custos no Ollama

- Observação de `2026-11-13T00:00:00+00:00` e revisão da correção `0b8eb47`.
- Retestar ao alterar os adaptadores, introduzir um gateway ou mudar a política de retoma.

## Evidência e correção

Dois pedidos diferentes receberam o mesmo identificador `chatcmpl-944` no endpoint
compatível com OpenAI. A restrição de unicidade de `cost_entry` impediu o segundo
acerto. A resposta já tinha chegado e o trabalho voltou à fila.

O [adaptador](../../src/marketing_agent/llm/openai_adapter.py) distingue servidores
compatíveis e identifica aí a chamada como `compat:<uuid>:<id-original>`.
O identificador original permanece visível para correlação. O acerto da mesma reserva
continua idempotente. Os testes com respostas simuladas reproduziram a colisão.
O [ensaio completo posterior](2026-11-13T13-51-00+00-00_fumo_real_plano02b_percurso_completo_com_imagem.md)
terminou com 39 lançamentos sem repetição de identificadores.

## Risco na retoma

O UUID local identifica uma chamada ao adaptador. Uma nova chamada pode cobrar de novo.
Se a gravação falhar depois de o fornecedor responder, o
[motor](../../src/marketing_agent/harness/engine.py) tenta marcar a reserva como
`unknown_outcome` e propaga o erro. Uma falha da execução de texto pode resultar
numa nova tentativa do [worker](../../src/marketing_agent/jobs/worker.py).
A revisão estática identificou esse risco. Não foi reproduzida uma dupla cobrança.

Antes de autorizar um fornecedor pago, verificar a unicidade dos identificadores por
adaptador, a conciliação de reservas e o comportamento numa interrupção entre resposta
e gravação. Para reexaminar a alteração original, usar `git show 0b8eb47 --stat`.
Ver a prova de recuperação na [etapa C](../docs/2026-12-19T10-06-57+00-00_plano_execucao_v3.md).
