"""Push for SAIC backends other than the EU one.

An MG4 in Australia, Dec 2026 (mg-saic-ha discussion #506): push connected,
start alerts reached the message queue and the iSmart AU app, but never the
token, which was registered under the EU app's Firebase project. Each backend
pushes through its own app's project, and Google only delivers to a token
registered under that project.
"""

from __future__ import annotations

import re
from unittest.mock import AsyncMock, patch
from urllib.parse import parse_qs

import pytest

from saic_ismart_client_ng import SaicApi, push_binding
from saic_ismart_client_ng.api.schema import LoginResp
from saic_ismart_client_ng.model import SaicApiConfiguration
from saic_ismart_client_ng.push import (
    PUSH_APP_AU,
    PUSH_APP_BR,
    PUSH_APP_EU,
    PUSH_APP_IL,
    PUSH_APP_TH,
    PUSH_APP_TR,
    PUSH_APPS,
    REGION_PUSH_APPS,
    PushCredentials,
    SaicPushClient,
    _constants,
    _constants as constants,
    push_app_for_configuration,
    push_app_for_region,
)
from saic_ismart_client_ng.push.register import register, unregister
from saic_ismart_client_ng.push_binding import push_device_id_suffix

from .fake_mcs import FakeMcsServer, eventually
from .test_push_register import FakeGoogle, _client

CREDS_EU = PushCredentials("111", "222", "token-eu", fid="fa", refresh_token="ra")
CREDS_AU = PushCredentials(
    "333", "444", "token-au", fid="fb", refresh_token="rb", app="au"
)


def _ignore(_message: object) -> None:
    return None


class TestApps:
    def test_the_au_nz_app(self) -> None:
        assert PUSH_APP_AU.package == "com.saicmotor.iov.au"
        assert PUSH_APP_AU.project_id == "mg-ismart-au"
        assert PUSH_APP_AU.sender_id == "715882730607"
        assert PUSH_APP_AU.app_id.startswith("1:715882730607:android:")
        assert PUSH_APP_AU.cert_sha1 == "83F41B484D97CCFC139610928E83758E6A0A0C3A"

    def test_the_latin_america_app(self) -> None:
        assert PUSH_APP_BR.package == "com.saicmotor.iov.sa"
        assert PUSH_APP_BR.project_id == "mg-ismart-latam-android"
        assert PUSH_APP_BR.sender_id == "695902297299"
        assert PUSH_APP_BR.cert_sha1 == "39D1D857F37FC87566FFB4F64E5B39F25AF55D57"

    def test_the_israel_app(self) -> None:
        assert PUSH_APP_IL.package == "com.mgismart.israel"
        assert PUSH_APP_IL.project_id == "mg-ismart-israel"
        assert PUSH_APP_IL.sender_id == "945627696796"
        assert PUSH_APP_IL.cert_sha1 == "7833C94929F89E0E20FB3824DA81CAE820893108"

    def test_the_turkey_app(self) -> None:
        assert PUSH_APP_TR.package == "com.mgismart.turkeyapp"
        assert PUSH_APP_TR.project_id == "mg-ismart-turkey"
        assert PUSH_APP_TR.sender_id == "672451647285"
        assert PUSH_APP_TR.cert_sha1 == "001A8F7A21654033B617980E703A3629CD2811D3"

    def test_the_thailand_app(self) -> None:
        assert PUSH_APP_TH.package == "com.saicmotor.ismartthai"
        assert PUSH_APP_TH.project_id == "mg-thailand-e0ceb"
        assert PUSH_APP_TH.sender_id == "870733941442"
        assert PUSH_APP_TH.cert_sha1 == "DD9E30C1EB0AA5A9BC34121604B78488D206FD48"

    def test_app_and_login_suffix_agree_for_every_region(self) -> None:
        # Registering as one app and logging in as another gets no pushes.
        assert set(REGION_PUSH_APPS) == set(push_binding.REGION_DEVICE_ID_SUFFIXES)
        for region, app in REGION_PUSH_APPS.items():
            assert app.device_suffix == push_device_id_suffix(None, region), region

    def test_every_app_is_complete(self) -> None:
        for app in PUSH_APPS.values():
            assert re.fullmatch(r"AIza[0-9A-Za-z_-]{35}", app.api_key), app
            assert re.fullmatch(r"[0-9A-F]{40}", app.cert_sha1), app
            assert app.app_id.startswith(f"1:{app.sender_id}:android:"), app
            assert app.version_code.isdigit(), app

    def test_the_api_key_stays_out_of_repr(self) -> None:
        assert PUSH_APP_AU.api_key not in repr(PUSH_APP_AU)

    def test_the_old_names_are_still_the_eu_app(self) -> None:
        assert constants.FCM_SENDER_ID == PUSH_APP_EU.sender_id == "50558369982"
        assert constants.FCM_ANDROID_PACKAGE == "com.saicmotor.iov.europe"
        assert constants.FCM_PROJECT_ID == "mg-ismart-eu"

    @pytest.mark.parametrize(
        ("region", "app"),
        [
            ("au", PUSH_APP_AU),
            ("AU", PUSH_APP_AU),
            ("eu", PUSH_APP_EU),
            ("br", PUSH_APP_BR),
            ("il", PUSH_APP_IL),
            ("use", PUSH_APP_BR),  # Mexico: own server, LATAM app
            ("tr", PUSH_APP_TR),
            ("th", PUSH_APP_TH),
            ("gcc", PUSH_APP_EU),  # not known yet: what it had before
            ("za", PUSH_APP_EU),
            ("id", PUSH_APP_EU),
            (None, PUSH_APP_EU),
            ("", PUSH_APP_EU),
        ],
    )
    def test_by_region(self, region: str | None, app: object) -> None:
        assert push_app_for_region(region) is app


@pytest.mark.asyncio
async def test_registering_for_the_au_app_uses_its_project_throughout() -> None:
    google = FakeGoogle()
    async with _client(google) as client:
        credentials = await register(client, PUSH_APP_AU)
    assert credentials.app == "au"
    assert credentials.push_app is PUSH_APP_AU
    installations = google.request_to("/installations")
    assert "/projects/mg-ismart-au/" in str(installations.url)
    assert installations.headers["x-goog-api-key"] == PUSH_APP_AU.api_key
    assert installations.headers["X-Android-Package"] == "com.saicmotor.iov.au"
    assert installations.headers["X-Android-Cert"] == PUSH_APP_AU.cert_sha1
    auth = google.request_to("authTokens:generate")
    assert "/projects/mg-ismart-au/installations/fid123/" in str(auth.url)
    body = {
        k: v[0]
        for k, v in parse_qs(google.request_to("/register3").content.decode()).items()
    }
    assert body["sender"] == body["subtype"] == body["X-subtype"] == "715882730607"
    assert body["app"] == "com.saicmotor.iov.au"
    assert body["gmp_app_id"] == PUSH_APP_AU.app_id
    assert body["app_ver_name"] == "2.2.9"


@pytest.mark.asyncio
async def test_the_default_is_still_the_eu_app() -> None:
    google = FakeGoogle()
    async with _client(google) as client:
        credentials = await register(client)
    assert credentials.app == "eu"
    assert "/projects/mg-ismart-eu/" in str(google.request_to("/installations").url)


@pytest.mark.asyncio
async def test_unregister_uses_the_app_it_was_registered_under() -> None:
    google = FakeGoogle()
    async with _client(google) as client:
        await unregister(client, CREDS_AU)
    delete = google.requests[-1]
    assert delete.method == "DELETE"
    assert "/projects/mg-ismart-au/installations/fb" in str(delete.url)
    assert delete.headers["x-goog-api-key"] == PUSH_APP_AU.api_key


def test_a_mexican_registration_is_found_again_when_reloaded() -> None:
    # Saved under the app's name ("br"), not the region code ("use").
    app = push_app_for_region("use")
    saved = PushCredentials("1", "2", "t", app=app.name)
    assert PushCredentials.from_dict(saved.as_dict()).push_app is app


def test_saved_credentials_keep_their_app() -> None:
    assert PushCredentials.from_dict(CREDS_AU.as_dict()) == CREDS_AU
    # Saved before 0.11.0: no app, which was always the EU one.
    old = CREDS_EU.as_dict()
    old.pop("app")
    assert PushCredentials.from_dict(old).push_app is PUSH_APP_EU


@pytest.mark.asyncio
async def test_credentials_for_another_app_are_replaced_at_start() -> None:
    async with FakeMcsServer() as server:
        push = SaicPushClient(
            _ignore, credentials=CREDS_EU, connect=server.connect, push_app=PUSH_APP_AU
        )
        with (
            patch(
                "saic_ismart_client_ng.push.client.register",
                new=AsyncMock(return_value=CREDS_AU),
            ) as register_mock,
            patch(
                "saic_ismart_client_ng.push.client.unregister",
                new=AsyncMock(return_value=True),
            ) as unregister_mock,
        ):
            credentials = await push.start()
        assert credentials == CREDS_AU
        assert register_mock.await_args is not None
        assert register_mock.await_args.args[1] is PUSH_APP_AU
        assert unregister_mock.await_args is not None
        assert unregister_mock.await_args.args[1] == CREDS_EU
        await eventually(lambda: push.connected)
        await push.stop()


@pytest.mark.asyncio
async def test_credentials_for_the_same_app_are_kept() -> None:
    async with FakeMcsServer() as server:
        push = SaicPushClient(
            _ignore, credentials=CREDS_AU, connect=server.connect, push_app=PUSH_APP_AU
        )
        with patch(
            "saic_ismart_client_ng.push.client.register", new=AsyncMock()
        ) as register_mock:
            await push.start()
        register_mock.assert_not_awaited()
        await push.stop()


class TestSuffix:
    @pytest.mark.parametrize(
        ("value", "expected"),
        [
            (None, "europecar"),
            ("", "europecar"),
            ("   ", "europecar"),
            ("aucar", "aucar"),
            (" au car ", "aucar"),
            ("###aucar", "europecar"),
        ],
    )
    def test_cleaned(self, value: str | None, expected: str) -> None:
        assert push_device_id_suffix(value) == expected

    @pytest.mark.parametrize(
        ("region", "expected"),
        [
            ("au", "au"),
            ("AU", "au"),
            (" au ", "au"),
            ("eu", "europecar"),
            ("br", "sacar"),
            ("il", "israel"),
            ("use", "sacar"),
            ("tr", "turkey"),
            ("th", "AndroidThaiBom3"),
            ("gcc", "europecar"),
            (None, "europecar"),
        ],
    )
    def test_region_default_when_not_set(
        self, region: str | None, expected: str
    ) -> None:
        assert push_device_id_suffix(None, region) == expected
        assert push_device_id_suffix("  ", region) == expected
        assert push_device_id_suffix("#bad", region) == expected

    def test_explicit_value_beats_region(self) -> None:
        assert push_device_id_suffix("aucar", "au") == "aucar"

    def test_each_app_carries_its_own_suffix(self) -> None:
        assert PUSH_APP_EU.device_suffix == "europecar"
        assert PUSH_APP_AU.device_suffix == "au"
        assert PUSH_APP_BR.device_suffix == "sacar"
        assert PUSH_APP_IL.device_suffix == "israel"
        assert PUSH_APP_TR.device_suffix == "turkey"
        assert PUSH_APP_TH.device_suffix == "AndroidThaiBom3"

    @pytest.mark.asyncio
    async def test_login_uses_it(self) -> None:
        config = SaicApiConfiguration(
            "user@example.com",
            "password",
            push_token="abc:APA91xyz",
            push_device_suffix="aucar",
        )
        api = SaicApi(config)
        with patch.object(
            SaicApi,
            "execute_api_call",
            new=AsyncMock(return_value=LoginResp(access_token="t", expires_in=3600)),
        ) as call:
            await api.login()
        await api.close()
        assert call.await_args is not None
        assert call.await_args.kwargs["form_body"]["deviceId"] == "abc:APA91xyz###aucar"


class TestAppByTenantAndRegion:
    """The app is chosen from the whole login setup (tenant and region).

    So another brand's app on the same region (MAXUS Europe: tenant 590224,
    region "eu") can be added.
    """

    def test_mg_presets_pick_their_region_app(self) -> None:
        au = SaicApiConfiguration.mg_au("u@example.com", "p")
        eu = SaicApiConfiguration.mg_eu("u@example.com", "p")
        assert push_app_for_configuration(au) is PUSH_APP_AU
        assert push_app_for_configuration(eu) is PUSH_APP_EU

    def test_unknown_tenant_keeps_the_region_app(self) -> None:
        maxus = SaicApiConfiguration.maxus_eu("u@example.com", "p")
        assert push_app_for_configuration(maxus) is PUSH_APP_EU  # as before

    def test_a_tenants_own_app_wins(self, monkeypatch: pytest.MonkeyPatch) -> None:
        fake = PUSH_APP_AU  # stands in for a future MAXUS app
        monkeypatch.setitem(_constants.TENANT_PUSH_APPS, ("590224", "eu"), fake)
        maxus = SaicApiConfiguration.maxus_eu("u@example.com", "p")
        mg = SaicApiConfiguration.mg_eu("u@example.com", "p")
        assert push_app_for_configuration(maxus) is fake
        assert push_app_for_configuration(mg) is PUSH_APP_EU

    def test_a_tenants_own_suffix_wins(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setitem(
            push_binding.TENANT_DEVICE_ID_SUFFIXES, ("590224", "eu"), "maxuscar"
        )
        assert push_device_id_suffix(None, "eu", "590224") == "maxuscar"
        assert push_device_id_suffix(None, "eu", "459771") == "europecar"
        assert push_device_id_suffix(None, "eu") == "europecar"
        assert push_device_id_suffix("forced", "eu", "590224") == "forced"
