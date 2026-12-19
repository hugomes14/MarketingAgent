# Validação local de 14 de dezembro de 2026 — referência anterior à v3

Em 14 de dezembro de 2026, a branch `agent/2026-12-14_plano02` integrou o
trabalho de `92a0903` na base `fd8c415`. O commit de integração é `eae2681`.
Os PRs 18 e 19 tinham integrado a comparação cega e a oficina 3D na branch
do Plano 2B. O PR 20 contém uma implementação alternativa da avaliação.
A integração usa a migração 0004 dos PRs 18 e 19.

| Parte | Alterações relevantes para a aceitação |
| --- | --- |
| 2A e 2B | Os dois percursos de escrita exigem apoio factual na base. O fumo regista os códigos de violação da última revisão. As imagens GPT Image 2.5 Flare têm reserva estimada e acerto por tokens. A configuração local usa fundos simulados. |
| 2C | O painel e a CLI apresentam o teto exato antes da confirmação. Corrigir uma resposta recupera os valores anteriores. O relatório revelado inclui as notas e permite investigar corridas sem pares comparáveis. Uma decisão por papel exige pelo menos um par. A reconciliação encerra itens ligados a trabalhos terminados com identificadores inconsistentes. |
| 2D | A oficina associa falhas ao trabalho que as originou. Uma atualização de estado bloqueada expira aos 30 segundos e o browser volta a tentar. |

## Resultados locais em 14 de dezembro

O ambiente de teste utilizou Python 3.12.16, as dependências do `uv.lock`,
PostgreSQL 17.6 numa base descartável em loopback e Chromium com WebGL por software.

| Verificação | Resultado |
| --- | --- |
| Suite principal | 3133 passaram na execução completa. Corrigiu-se a asserção que comparava um objeto HTTP com 303 e o teste passou na repetição. Total de 3134 testes distintos aprovados. |
| Chromium | 53 passaram na execução conjunta. Dois testes de ponta a ponta encontraram um driver Playwright ainda aberto. Depois de limitar as fixtures ao pacote `tests/browser`, passaram em sequência o teste de navegação da oficina e os dois percursos afetados. Total de 55 testes distintos aprovados. |
| Análise estática | `ruff check .`, `ruff format --check .` e `mypy src scripts` passaram. O mypy analisou 162 ficheiros. |
| Distribuição | `uv build --offline` produziu o wheel e o arquivo fonte. Confirmaram-se no wheel os módulos Three.js, a fonte, o formulário de avaliação e o prompt do percurso simples. A CLI respondeu a `--help`. |

Os custos de imagem foram validados com respostas simuladas do SDK. Os resultados
desta página dizem respeito à revisão indicada e não certificam a migração.

## Protocolo de avaliação humana

Usar uma cópia isolada no PC para os ensaios. A primeira semana real fica reservada
para o Raspberry Pi, conforme o [plano de execução](2026-12-19T10-06-57+00-00_plano_execucao_v3.md).

1. Abrir a oficina com a estratégia e o kit aprovados. Gerar uma semana,
   rever texto e imagem, trocar uma foto, carregar outra à mão e aprovar a
   revisão mais recente. Registar o parecer e os códigos de violação obtidos.
2. Rever os oito briefs de `evals/briefs_v1.yaml` contra os pilares e as
   referências reais. Substituir o marcador de preço e atualizar a versão do conjunto.
3. Abrir **Resumo → Comparação cega de pacotes**, confirmar a estimativa para
   16 pacotes e deixar o worker concluir. Avaliar os oito pares, corrigir uma
   resposta e revelar. Exportar o relatório com `marketing-agent eval report RUN_ID`.
4. Registar uma decisão para cada papel. Uma decisão de simplificar ou retirar
   um papel requer uma alteração ao pipeline e o respetivo teste.
5. Verificar a oficina em PC e telemóvel. Medir a cena com `/?medir=1`,
   experimentar o teclado e a vista 2D, observar uma geração real e confirmar
   a atualização da oficina depois de aprovar a semana.

Os resultados históricos com Ollama estão nos registos do
[lote de três publicações](../Knowledge/2026-11-13T13-51-00+00-00_fumo_real_plano02b_percurso_completo_com_imagem.md)
e do [par de comparação](2026-11-13_fumo_ollama_plano02c.md).
