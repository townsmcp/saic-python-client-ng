"""How a push registration is presented to SAIC at login.

Kept free of any push dependency (protobuf) so ``login`` works without it.
"""

from __future__ import annotations

# The real Android app logs in with ``deviceId=<fcm token>###europecar`` and
# ``deviceType=1`` (the iOS app uses 0). SAIC binds push delivery to whichever
# session logged in last with such a deviceId.
PUSH_DEVICE_ID_SUFFIX = "europecar"


def push_device_id_suffix(suffix: str | None) -> str:
    """Return the deviceId suffix to log in with.

    ``suffix`` if usable, else the EU app's ``europecar``.
    Other regions' apps may use their own (the AU/NZ app's isn't known: its
    code is protected), so callers can set it (SaicApiConfiguration
    push_device_suffix). Spaces are dropped; a value containing ``#`` (the
    separator) or nothing usable falls back to the default.
    """
    value = "".join((suffix or "").split())
    if not value or "#" in value:
        return PUSH_DEVICE_ID_SUFFIX
    return value


PUSH_DEVICE_TYPE = "1"
