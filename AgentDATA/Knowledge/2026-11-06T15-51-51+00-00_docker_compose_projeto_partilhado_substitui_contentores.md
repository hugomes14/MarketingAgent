# Isolamento dos projetos Docker Compose

- Observação de `2026-11-06T15:51:51+00:00`, corrigida no repositório.
- Retestar ao mudar os ficheiros Compose ou adicionar outro ambiente.

## Evidência

Quando os dois ficheiros usavam o mesmo projeto implícito e o serviço `postgres`,
arrancar a segunda base recriava o contentor da primeira. O painel perdeu a ligação.
Os dados de desenvolvimento sobreviveram no volume nomeado.

## Contrato atual

| Ficheiro | Projeto | Porta local | Dados |
| --- | --- | --- | --- |
| [Desenvolvimento](../../compose.dev.yaml) | `marketing_agent_dev` | 5434 | Volume persistente |
| [Testes](../../compose.test.yaml) | `marketing_agent_test` | 5433 | Efémeros em tmpfs |

## Verificação

```bash
docker compose -f compose.dev.yaml ps
docker compose -f compose.test.yaml ps
uv run pytest tests/test_compose.py
```

Ao alterar o nome do projeto, identificar primeiro os volumes e preparar a cópia
e o restauro. Os dados existentes podem continuar no volume associado ao nome antigo.
