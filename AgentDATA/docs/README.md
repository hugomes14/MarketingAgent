# Documentação do Marketing AI Manager

## Planeamento em vigor

- [Plano mestre v3](2026-12-19T10-03-07+00-00_plano_mestre_v3.md) — decisões de produto, seis papéis, limites de autonomia e critérios da entrega.
- [Execução da v3](2026-12-19T10-06-57+00-00_plano_execucao_v3.md) — etapas A a F, ensaios no PC e primeira semana real no Raspberry Pi.

O [README do projeto](../../README.md) descreve o software que existe hoje.
Os planos descrevem a transição prevista.

## Provas e verificações

| Registo | Alcance |
| --- | --- |
| [Validação local de 14 de dezembro](2026-12-14_fecho_tecnico_plano_02.md) | Testes, distribuição e verificações manuais da versão anterior à v3 |
| [Comparação com Ollama](2026-11-13_fumo_ollama_plano02c.md) | Um par sintético, sem avaliação humana |
| [Verificação de identidade do painel](2026-11-06T14-26-00+00-00_checklist_prova_autenticacao_painel.md) | Lista para a instalação real, ainda sem resultado registado |
| [Conhecimento técnico](../Knowledge/README.md) | Ensaios de geração, problemas observados e testes de regressão |

Criar novos documentos com o [modelo](document_template.md) e o nome
`{timestamp}_{descricao}.md`. A CLI também exporta aqui relatórios de avaliação.
Rever as notas do responsável antes de partilhar ou versionar um relatório.

## Consultar o histórico

A revisão Git `c2f2294` conserva o resumo original, os planos v1 e v2, os anexos,
as especificações 01 e 02, as notas de sessão e a triagem que antecedeu a v3.
Para consultar um ficheiro sem substituir o conteúdo atual, copiar o caminho da primeira
listagem e usar `git show` como no exemplo.

```bash
git ls-tree -r --name-only c2f2294 -- AgentDATA resumo_marketing_ai_manager.md
git show c2f2294:AgentDATA/docs/2026-11-05T21-10-57+00-00_plano_mestre_marketing_ai_manager.md
```
