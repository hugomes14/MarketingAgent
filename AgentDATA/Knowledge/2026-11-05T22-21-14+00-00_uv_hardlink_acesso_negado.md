# Falha ao criar hardlinks com uv no Windows

- Registo de `2026-11-05T22:21:14+00:00`, revisto em 19 de dezembro.
- Retestar ao mudar de ambiente, cache ou versão do uv.

## Evidência e alcance

Num ambiente novo do agente em Windows 11 com uv 0.13.6, `uv sync --frozen` falhou
ao criar uma ligação física entre a cache e o ambiente virtual, com
`failed to hardlink file` e `os error 5`. O modo de cópia permitiu concluir a instalação.
Em 6 de novembro, em WSL2 com Ubuntu 24.04 e uv 0.13.7, a instalação funcionou
sem essa alteração. O resultado depende do ambiente.

## Repetição

Se ocorrer o mesmo erro, ensaiar a alternativa no terminal em causa.

```powershell
uv sync --frozen --link-mode copy
```

A cópia usa mais disco. Manter a configuração do projeto inalterada enquanto o erro
estiver limitado a uma instalação.
