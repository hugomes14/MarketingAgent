"""Relatorio restrito a revelacao, limitacoes visiveis e decisoes humanas com CSRF."""

from content_rig import package_pass
from eval_accounting import add_exposure
from eval_panel_fixtures import evaluation

from marketing_agent.db.models import AgentRun, CostReservation
from marketing_agent.evals.blind import JudgementInput
from marketing_agent.evals.report import render_markdown
from marketing_agent.llm.fake_scenarios import simple_package

__all__ = ["evaluation"]


def test_report_shows_estimate_vs_actual_and_limits(evaluation):
    panel, rig = evaluation
    run_id = rig.start()
    path = f"/avaliacao/{run_id}"
    assert panel.get(path + "/relatorio").status_code == 409
    judging = panel.app.state.panel.evals.judging
    for item in rig.items(run_id):
        rig.process(item, simple_package() if item.path == "simples" else package_pass())
    for index in (1, 2):
        judging.record(
            rig.brand_id,
            run_id,
            index,
            JudgementInput(better="empate", errors_a=[], errors_b=[], edit_a="0", edit_b="1"),
            1,
            None,
            "ana",
        )
    judging.reveal(rig.brand_id, run_id, "ana")
    reservation_id = add_exposure(rig, rig.items(run_id)[0], "0.07", "unknown_outcome")
    with rig.factory.begin() as session:
        reservation = session.get_one(CostReservation, reservation_id)
        session.get_one(AgentRun, reservation.run_id).ended_at = None
    page = panel.get(path + "/relatorio")
    assert page.status_code == 200
    assert "Contabilidade incompleta" in page.text and "desfecho desconhecido" in page.text
    assert "0.0700" in page.text and "Tempos incompletos" in page.text
    for text in (
        "6.0000",
        "0.0000",
        "Poucos briefs",
        "Um só avaliador",
        "Sem causalidade",
        "0 pares decisivos",
        "soma das durações das execuções do motor (exclui orquestração e armazenamento)",
    ):
        assert text in page.text
    assert (
        panel.post(
            path + "/decisao",
            {"role": "revisor", "decision": "manter", "justificacao": "<script>texto</script>"},
        ).status_code
        == 303
    )
    page = panel.get(path + "/relatorio")
    assert "&lt;script&gt;texto" in page.text and "<script>texto" not in page.text
    assert panel.post(path + "/decisao", with_token=False).status_code == 403
    assert panel.client.get(path + "/relatorio").status_code in (401, 403)


def test_revealed_report_uses_active_notes_and_time_without_markdown_injection(evaluation):
    panel, rig = evaluation
    run_id = rig.start()
    for item in rig.items(run_id):
        rig.process(item, simple_package() if item.path == "simples" else package_pass())
    services = panel.app.state.panel.evals
    judging = services.judging
    old = JudgementInput(
        better="a", errors_a=[], errors_b=[], edit_a="0", edit_b="1", note="Nota antiga"
    )
    first = judging.record(rig.brand_id, run_id, 1, old, 60, None, "ana")
    note = "Nota final\r- Sem nova linha\n<script>"
    current = old.model_copy(update={"note": note})
    judging.record(rig.brand_id, run_id, 1, current, 10, first, "ana")
    judging.record(rig.brand_id, run_id, 2, old.model_copy(update={"note": None}), 20, None, "ana")
    assert "Nota final" not in panel.get(f"/avaliacao/{run_id}").text
    judging.reveal(rig.brand_id, run_id, "ana")
    services.report.record_role_decision(
        rig.brand_id, run_id, "designer", "manter", "Mantém\r- Outra decisão", "ana"
    )
    page = panel.get(f"/avaliacao/{run_id}/relatorio")
    text = render_markdown(services.report.build(rig.brand_id, run_id))
    for output in (page.text, text):
        assert "Nota antiga" not in output and "Nota final" in output
        assert "Tempo médio por par" in output and "15.0 s" in output
        assert "&lt;script&gt;" in output
    assert "\r" not in text and "\n- Sem nova linha" not in text and "\n- Outra decisão" not in text


def test_failed_run_keeps_diagnostics_without_role_decisions(evaluation):
    panel, rig = evaluation
    run_id = rig.start()
    path = f"/avaliacao/{run_id}"
    for item in rig.items(run_id):
        rig.handler.fail_job(rig.claim(item), "worker morto", retry=False)
    assert panel.post(path + "/revelar").status_code == 303
    page = panel.get(path + "/relatorio")
    assert page.status_code == 200 and "Custo contabilizado" in page.text
    assert "Sem pares comparáveis" in page.text and "Registar decisão" not in page.text
    response = panel.post(
        path + "/decisao",
        {"role": "designer", "decision": "manter", "justificacao": "Sem amostra"},
    )
    assert response.status_code == 409
    report = panel.app.state.panel.evals.report.build(rig.brand_id, run_id)
    assert not report.decisions and "Sem pares comparáveis" in render_markdown(report)
