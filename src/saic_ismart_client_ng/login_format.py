"""How each regional app presents its login to SAIC.

Every app captured so far logs in the way the EU one does, except Thailand's.
"""

from __future__ import annotations

import base64
from dataclasses import dataclass

from saic_ismart_client_ng.crypto_utils import sha1_hex_digest
from saic_ismart_client_ng.push_binding import MG_TENANT_ID


@dataclass(frozen=True)
class LoginFormat:
    """The parts of the ``oauth/token`` request that differ between apps."""

    # The app's own client id and secret: the same for every user of the app.
    authorization: str = "Basic c3dvcmQ6c3dvcmRfc2VjcmV0"
    password_is_base64: bool = False  # otherwise SHA-1
    language: str | None = "EN"  # None: the field isn't sent
    # Phone numbers are sent with their leading 0, even if typed without it.
    phone_needs_leading_zero: bool = False
    # What follows ``###`` in the deviceId when logging in without a push token.
    device_app_id: str = "com.saicmotor.europecar"

    def encode_password(self, password: str) -> str:
        if self.password_is_base64:
            return base64.b64encode(password.encode()).decode("ascii")
        return sha1_hex_digest(password)

    def phone_number(self, number: str) -> str:
        if (
            self.phone_needs_leading_zero
            and number.isdigit()
            and not number.startswith("0")
        ):
            return f"0{number}"
        return number


DEFAULT_LOGIN_FORMAT = LoginFormat()

# MG Thailand (com.saicmotor.ismartthai 2.0.6), captured from its login on
# 24 Dec 2026 with a made-up number and password. The base64 password, the
# separate header and the device_app_id were first worked out by Tan Suwandecha
# (upstream pull request 72).
THAI_LOGIN_FORMAT = LoginFormat(
    authorization="Basic YXBwOmFwcF9zZWNyZXQ=",
    password_is_base64=True,
    language=None,
    phone_needs_leading_zero=True,
    device_app_id="com.saicmotor.ismartthai",
)

# By (tenant id, region code). Everything else logs in like the EU app.
LOGIN_FORMATS: dict[tuple[str, str], LoginFormat] = {
    (MG_TENANT_ID, "th"): THAI_LOGIN_FORMAT,
}


def login_format_for(region: str | None, tenant_id: str | None = None) -> LoginFormat:
    """Return how the app for this region (and tenant) logs in."""
    key = (
        (tenant_id or "").strip() or MG_TENANT_ID,
        (region or "").strip().lower(),
    )
    return LOGIN_FORMATS.get(key, DEFAULT_LOGIN_FORMAT)
