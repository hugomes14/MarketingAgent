# Verificação da autenticação do painel na instalação de destino

- Timestamp: `2026-11-06T14:26:00+00:00`
- Autor: `agent`
- Âmbito da prova — percurso de acesso ao painel através do proxy configurado.
- Estado — sem resultado real registado. Os [testes de autenticação](../../tests/panel/test_auth.py)
  cobrem o código. Registar separadamente a prova com o proxy e o Docker da instalação.

## Preparacao

- [ ] Painel a escutar numa porta local sem publicar essa porta noutra interface do anfitriao.
- [ ] `tailscale serve` a apontar para o painel, na rede Docker partilhada com o `tailscaled`.
- [ ] Registar o IP (ou a CIDR da rede Docker) com que o painel ve o `tailscaled`
      (`request.client.host`) e coloca-lo em `PANEL_TRUSTED_PROXY`.
- [ ] `PANEL_ALLOWED_LOGINS` com o login do dono; confirmar que nao esta vazio.
- [ ] `PANEL_ALLOWED_HOSTS` com o hostname real do `tailscale serve` (sem porta, ex.:
      `painel.<tailnet>.ts.net`) alem de `127.0.0.1`/`localhost`; sem ele o dono recebe 400.

## Servidor ASGI

Requisito: uvicorn arrancado com `proxy_headers=False` (`--no-proxy-headers`) e
`FORWARDED_ALLOW_IPS` nao definido no ambiente do contentor. Com a reescrita ativa,
`request.client` vem de `X-Forwarded-For` e a verificacao de origem deixa de valer
(ver [autenticação](../../src/marketing_agent/panel/auth.py)). O [comando serve](../../src/marketing_agent/cli.py)
desativa a reescrita e recusa `FORWARDED_ALLOW_IPS` definido.

- [ ] Confirmar a linha de comando do uvicorn e `env | grep FORWARDED` vazio no contentor.
- [ ] Peer direto (nao confiavel) com `X-Forwarded-For: <IP do proxy>` e login forjado -> 403.
- [ ] Se o proxy partilha o namespace de rede (peer `127.0.0.1` em `PANEL_TRUSTED_PROXY`), o dono
      pelo Serve continua autenticado (200), sem o uvicorn trocar o peer pelo IP da tailnet.

## Provas e resultado esperado

| # | Pedido | Esperado |
| --- | --- | --- |
| 1 | Do dispositivo do dono, pelo URL do Serve | 200, utilizador reconhecido |
| 2 | De outro contentor da rede Docker, direto a porta do painel, com `Tailscale-User-Login` forjado igual ao do dono | 403 "Acesso negado." |
| 3 | Idem, com `X-Forwarded-For: 127.0.0.1` adicionado | 403 (cabecalho ignorado) |
| 4 | Pela origem publica/Funnel (se existir) | painel inalcancavel; nunca 200 |
| 5 | Pelo Serve, a partir de dispositivo `tagged` | 401 (sem cabecalho de utilizador) |
| 6 | Pelo Serve, com utilizador da tailnet fora de `PANEL_ALLOWED_LOGINS` | 403 "Acesso negado." |
| 7 | Pelo Serve, cliente envia `Tailscale-User-Login` forjado no pedido | Serve substitui/remove; vale a identidade real |
| 8 | Arrancar o painel com `PANEL_ALLOWED_LOGINS=[]` | Arranque recusado pela [validação da aplicação](../../src/marketing_agent/panel/app.py) |
| 9 | Pelo Serve, com o hostname real da tailnet em `PANEL_ALLOWED_HOSTS` | 200 (o hostname real tem de estar na lista) |
| 10 | Direto ao painel (peer confiavel) com `Host: evil.example` e login valido | 400 "Pedido recusado." (DNS rebinding) |

## Registo

- [ ] Guardar comandos e respostas de cada linha (data, versao do Tailscale, IP do proxy).
- [ ] Confirmar nos logs: so motivo e IP do peer, nunca o login nem a lista.
- [ ] Qualquer desvio bloqueia a aprovacao de perfis, diagnosticos e estrategias pelo painel.
