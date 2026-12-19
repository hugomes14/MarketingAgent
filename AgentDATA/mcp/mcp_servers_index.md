# Integrações MCP

Nenhum servidor MCP de publicação está implementado no repositório.
O [plano mestre v3](../docs/2026-12-19T10-03-07+00-00_plano_mestre_v3.md)
prevê um servidor próprio para conteúdo orgânico no Instagram e Facebook.
A [etapa E](../docs/2026-12-19T10-06-57+00-00_plano_execucao_v3.md) define as provas necessárias.

## Meta — previsto

| Campo | Estado e limites |
| --- | --- |
| Origem e responsável | Implementação própria sobre as APIs oficiais, a cargo do responsável pelo MarketingAgent |
| Transporte | Por definir e validar nos ensaios do PC e na instalação do Raspberry Pi |
| Leitura | O serviço de recolha consulta as publicações e as métricas para o Analista |
| Escrita | Só o serviço de publicação pode preparar e enviar uma operação autorizada. O modelo não recebe uma ferramenta de publicação livre |
| Recuperação | Consultar o estado externo antes de repetir ou passar ao envio manual. Tratar os dois canais separadamente |
| Credenciais | Nomes de variáveis, ficheiros, permissões e rotação por definir. Usar o [exemplo sem valores reais](../secrets/mcp_credentials.example.json) |
| Validação | Simular respostas, confirmar isolamento entre leitura e envio e testar por canal em contas de teste. A prova de produção decorre no Pi |

Para ativar a integração, documentar o contrato com o [modelo de registo](mcp_server_registry_template.md)
e seguir o [procedimento MCP](../procedures/mcp-servers.md). A integração não inclui
gestão de anúncios, mensagens ou respostas a clientes.
