"""Images API com SDK falso, tabela real e acerto por tokens no motor."""

import base64
from dataclasses import replace
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from image_engine_rig import SIZE, ImageRig, make_image_rig, make_prompt, make_spec
from sqlalchemy.orm import Session, sessionmaker

from marketing_agent.budget.controller import RunCostLimitExceeded
from marketing_agent.budget.pricing import (
    ImagePrice,
    ImageTokens,
    ImageUsage,
    PriceBook,
    UnknownPrice,
    compute_image_cost_usd,
    load_model_prices,
    sync_model_prices,
)
from marketing_agent.clock import FixedClock
from marketing_agent.harness.engine import RunStatus
from marketing_agent.harness.image_calls import SETTLE_FAILED_MESSAGE, ImageAllowance
from marketing_agent.images.layouts import gradient_background
from marketing_agent.images.openai_images import OpenAiImageGenerator

MODEL = "gpt-image-2.5-flare"
PRICES = Path(__file__).resolve().parents[2] / "config" / "model_prices.yaml"
RESERVE = Decimal("0.460240")


@pytest.fixture
def image_api(
    session_factory: sessionmaker[Session], clock: FixedClock, brand_id: str, tmp_path: Path
) -> tuple[ImageRig, Mock]:
    key = tmp_path / "fake.key"
    key.write_text("chave-de-teste", encoding="utf-8")
    sdk = Mock()
    generate = sdk.images.with_raw_response.generate
    generate.return_value.headers = {"x-request-id": "req-image"}
    png = base64.b64encode(gradient_background(b"x" * 32)).decode("ascii")
    generate.return_value.parse.return_value = SimpleNamespace(
        data=[SimpleNamespace(b64_json=png)], size=SIZE, quality="medium"
    )
    rig = make_image_rig(
        session_factory,
        clock,
        brand_id,
        OpenAiImageGenerator(key, sdk_client=sdk),
        provider="openai",
        model_id=MODEL,
        with_image_prices=False,
    )
    sync_model_prices(session_factory, load_model_prices(PRICES))
    return rig, generate


def _usage(output: int = 1000) -> SimpleNamespace:
    return SimpleNamespace(
        input_tokens=100,
        input_tokens_details=SimpleNamespace(text_tokens=100, image_tokens=0),
        output_tokens=output,
        total_tokens=100 + output,
    )


@pytest.mark.parametrize(
    ("images", "text", "expected"), [(1000, 0, "0.030500"), (20_000, 15, "0.600500")]
)
def test_image_settles_measured_cost_even_above_estimate(
    image_api: tuple[ImageRig, Mock], images: int, text: int, expected: str
) -> None:
    rig, generate = image_api
    usage = _usage(images + text)
    if text:
        usage.output_tokens_details = {"image_tokens": images, "text_tokens": text}
    generate.return_value.parse.return_value.usage = usage
    allowance = ImageAllowance(2)
    result = rig.run(
        lambda ctx: ctx.generate_image(make_prompt(), SIZE, "medium"),
        allowance,
        spec=make_spec(max_cost_usd="1"),
    )
    assert result.status is RunStatus.SUCCEEDED
    generate.assert_called_once()
    assert generate.call_args.kwargs["model"] == MODEL
    assert generate.call_args.kwargs["n"] == 1
    assert allowance.remaining == 1
    [reservation] = rig.reservations()
    assert (reservation.status, reservation.reserved_usd) == ("settled", RESERVE)
    [entry] = rig.entries()
    assert entry.price_version == reservation.price_version == "2026-12-14"
    assert entry.provider_request_id == "req-image"
    assert entry.units == {"images": 1, "size": SIZE, "quality": "medium"}
    assert (entry.tokens_in, entry.tokens_out) == (100, images)
    assert entry.cost_usd == result.output.cost_usd == Decimal(expected)
    assert rig.run_row(result.run_id).cost_usd == Decimal(expected)


@pytest.mark.parametrize("case", ["missing", "image_input", "total", "boolean", "split", "zero"])
def test_image_unusable_usage_remains_unknown_without_retry(
    image_api: tuple[ImageRig, Mock], case: str
) -> None:
    rig, generate = image_api
    usage = _usage()
    if case == "image_input":
        usage.input_tokens_details = SimpleNamespace(text_tokens=99, image_tokens=1)
    elif case == "total":
        usage.total_tokens += 1
    elif case == "boolean":
        usage.input_tokens_details.image_tokens = False
    elif case == "split":
        usage.output_tokens_details = SimpleNamespace(image_tokens=900, text_tokens=5)
    elif case == "zero":
        usage = _usage(0)
    if case != "missing":
        generate.return_value.parse.return_value.usage = usage
    allowance = ImageAllowance(2)
    result = rig.run(lambda ctx: ctx.generate_image(make_prompt(), SIZE, "medium"), allowance)
    assert (result.status, result.message) == (RunStatus.NEEDS_HUMAN, SETTLE_FAILED_MESSAGE)
    generate.assert_called_once()
    assert allowance.remaining == 1
    assert rig.sleeps == [] and rig.entries() == []
    [reservation] = rig.reservations()
    assert (reservation.status, reservation.reserved_usd) == ("unknown_outcome", RESERVE)
    assert [step.error_class for step in rig.steps()] == ["unknown_outcome"]


def test_image_estimate_blocks_before_sdk_and_refunds_quota(
    image_api: tuple[ImageRig, Mock],
) -> None:
    rig, generate = image_api
    allowance = ImageAllowance(1)
    result = rig.run(
        lambda ctx: ctx.generate_image(make_prompt(), SIZE, "medium"),
        allowance,
        spec=make_spec(max_cost_usd="0.46"),
    )
    assert (result.status, result.limit) == (RunStatus.BLOCKED_LIMIT, RunCostLimitExceeded)
    generate.assert_not_called()
    assert allowance.remaining == 1 and not rig.entries() and not rig.reservations()


def test_image_reserve_is_versioned_and_excludes_fixed_prices(
    session_factory: sessionmaker[Session],
) -> None:
    sync_model_prices(session_factory, load_model_prices(PRICES))
    price = PriceBook(session_factory).get("openai", MODEL)
    assert price.image_token_reserve == ImageTokens(2048, 15000)
    for quality in ("low", "medium", "high"):
        assert compute_image_cost_usd(price, ImageUsage(2, SIZE, quality)) == RESERVE * 2
    with pytest.raises(UnknownPrice):
        compute_image_cost_usd(price, ImageUsage(1, "3840x2160", "high"))
    with pytest.raises(ValueError, match="imutavel"):
        sync_model_prices(session_factory, [replace(price, image_token_reserve=ImageTokens(1, 2))])
    with pytest.raises(ValueError, match="mutuamente exclusivos"):
        replace(price, per_image=(ImagePrice("medium", SIZE, Decimal("1")),))


@pytest.mark.parametrize("count", ["true", "0", "-1", "'50'", "null"])
def test_invalid_reserve_counts_rejected(tmp_path: Path, count: str) -> None:
    path = tmp_path / "bad.yaml"
    config = PRICES.read_text(encoding="utf-8")
    path.write_text(config.replace("output_tokens: 15000", f"output_tokens: {count}"))
    with pytest.raises(ValueError, match="image_token_reserve"):
        load_model_prices(path)
