"""Thailand logs in differently from every other region.

The expected values are the MG Thailand app's own login, captured on 24 Dec
2026 with a made-up number and password (upstream pull request 72,
mg-saic-ha issue #217).
"""

from __future__ import annotations

from typing import Any
from unittest.mock import AsyncMock, patch

import httpx
import pytest

from saic_ismart_client_ng import SaicApi
from saic_ismart_client_ng.api.schema import LoginResp
from saic_ismart_client_ng.login_format import (
    DEFAULT_LOGIN_FORMAT,
    THAI_LOGIN_FORMAT,
    login_format_for,
)
from saic_ismart_client_ng.model import SaicApiConfiguration

EU_HEADER = "Basic c3dvcmQ6c3dvcmRfc2VjcmV0"
THAI_HEADER = "Basic YXBwOmFwcF9zZWNyZXQ="
PASSWORD = "Test12345"  # noqa: S105


async def _login(config: SaicApiConfiguration) -> tuple[dict[str, str], dict[str, str]]:
    api = SaicApi(config)
    reply = LoginResp(access_token="token", expires_in=3600)  # noqa: S106
    with patch.object(
        SaicApi, "execute_api_call", new=AsyncMock(return_value=reply)
    ) as call:
        await api.login()
    await api.close()
    assert call.await_args is not None
    sent = call.await_args.kwargs
    return sent["form_body"], sent["headers"]


def _thai(number: str = "812345678", **kwargs: Any) -> SaicApiConfiguration:
    return SaicApiConfiguration.mg_th(
        number, PASSWORD, username_is_email=False, phone_country_code="66", **kwargs
    )


@pytest.mark.asyncio
async def test_thai_login_matches_the_apps_own() -> None:
    body, headers = await _login(_thai(push_token="abc:APA91xyz"))  # noqa: S106
    assert body == {
        "grant_type": "password",
        "username": "0812345678",
        "password": "VGVzdDEyMzQ1",
        "scope": "all",
        "deviceId": "abc:APA91xyz###AndroidThaiBom3",
        "deviceType": "1",
        "loginType": "1",
        "countryCode": "66",
    }
    assert headers["Authorization"] == THAI_HEADER


@pytest.mark.asyncio
async def test_thai_login_without_push_uses_the_thai_app_id() -> None:
    body, headers = await _login(_thai())
    assert body["deviceId"].startswith("simulator")
    assert body["deviceId"].endswith("###com.saicmotor.ismartthai")
    assert body["deviceType"] == "0"
    assert headers["Authorization"] == THAI_HEADER


@pytest.mark.asyncio
async def test_a_plain_configuration_for_region_th_logs_in_the_thai_way() -> None:
    # mg-saic-ha builds the configuration itself, without the preset.
    config = SaicApiConfiguration(
        "0812345678",
        PASSWORD,
        username_is_email=False,
        phone_country_code="66",
        base_uri="https://gateway-mg-th.soimt.com/api.app/v1/",
        region="TH",
    )
    body, headers = await _login(config)
    assert body["password"] == "VGVzdDEyMzQ1"  # noqa: S105
    assert body["deviceId"].endswith("###com.saicmotor.ismartthai")
    assert headers["Authorization"] == THAI_HEADER


@pytest.mark.asyncio
@pytest.mark.parametrize("region", ["eu", "au", "tr", "br", "il", "use", "id"])
async def test_every_other_region_is_unchanged(region: str) -> None:
    config = SaicApiConfiguration(
        "712345678",
        PASSWORD,
        username_is_email=False,
        phone_country_code="44",
        region=region,
    )
    body, headers = await _login(config)
    assert body["username"] == "712345678"
    assert body["password"] == "f988c245b3c789a608b34cd1b7c1b612542dbd09"  # noqa: S105
    assert body["language"] == "EN"
    assert body["deviceId"].endswith("###com.saicmotor.europecar")
    assert headers["Authorization"] == EU_HEADER


@pytest.mark.parametrize(
    ("typed", "sent"),
    [
        ("812345678", "0812345678"),
        ("0812345678", "0812345678"),
        ("someone@example.com", "someone@example.com"),
    ],
)
def test_thai_numbers_get_their_leading_zero(typed: str, sent: str) -> None:
    assert THAI_LOGIN_FORMAT.phone_number(typed) == sent


def test_numbers_elsewhere_are_sent_as_typed() -> None:
    assert DEFAULT_LOGIN_FORMAT.phone_number("712345678") == "712345678"


def test_a_password_that_is_not_ascii() -> None:
    assert THAI_LOGIN_FORMAT.encode_password("รหัส1") == "4Lij4Lir4Lix4LiqMQ=="


def test_another_brand_in_thailand_is_not_assumed_to_match() -> None:
    assert login_format_for("th", "590224") is DEFAULT_LOGIN_FORMAT
    assert login_format_for(" TH ", None) is THAI_LOGIN_FORMAT
    assert login_format_for(None) is DEFAULT_LOGIN_FORMAT


@pytest.mark.asyncio
async def test_a_padded_password_survives_the_form_encoding() -> None:
    # "=" and "+" mean something in a form body, so they must arrive escaped.
    config = _thai()
    api = SaicApi(config)
    seen: list[httpx.Request] = []

    async def send(_self: object, request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(
            200,
            request=request,
            json={"code": 0, "data": {"access_token": "t", "expires_in": 3600}},
        )

    with (
        patch("saic_ismart_client_ng.net.client.SaicApiClient.send", new=send),
        patch.object(SaicApiConfiguration, "password", new="~~~ÿ1"),  # base64: fn5+w78x
    ):
        await api.login()
    await api.close()
    form = dict(httpx.QueryParams(seen[0].content.decode()))
    assert form["password"] == "fn5+w78x"  # noqa: S105
    assert b"password=fn5%2Bw78x" in seen[0].content
