# Esquemas de saída no Ollama

- Ensaio de `2026-11-10T10:00:00+00:00` com `qwen2.5:14b` em WSL2.
- Retestar ao alterar a versão do servidor, o modelo ou o esquema enviado.

## Observação

No ensaio semanal de texto, o servidor devolveu HTTP 500 ao converter o esquema
em gramática. O erro reproduziu-se com pedidos isolados ao endpoint compatível com
OpenAI. A remoção seletiva de campos identificou duas causas nessa instalação.

- A expressão com `\d{4}` em `pattern` no campo da semana.
- Um limite de repetição grande na legenda. `maxLength` de 1500 funcionou.
  Os valores 2200 e 10000 falharam.

Depois de transferir validações para o código, três publicações chegaram a
`in_review`. O teste usava um Revisor de texto. O ensaio posterior com imagem
tem um [registo próprio](2026-11-13T13-51-00+00-00_fumo_real_plano02b_percurso_completo_com_imagem.md).

## Verificação no projeto

O [teste de regressão](../../tests/llm/test_output_schema_limits.py) verifica a ausência
de `pattern` e limita `maxLength` e `maxItems` a 1500 nos esquemas enumerados.
Este valor é uma precaução de compatibilidade do projeto. Os limites de negócio são
validados em código. Incluir os novos esquemas na cobertura durante a migração.

```bash
uv run pytest tests/llm/test_output_schema_limits.py
```

Para repetir com os modelos instalados, consultar o [ensaio Ollama](../tools/smoke_ollama.md).
Distinguir erros de formato, falhas de transporte e limites de contexto no diagnóstico.
