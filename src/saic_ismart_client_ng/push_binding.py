"""How a push registration is presented to SAIC at login.

Kept free of any push dependency (protobuf) so ``login`` works without it.
"""

from __future__ import annotations

# The real Android apps log in with ``deviceId=<fcm token>###<suffix>`` and
# ``deviceType=1`` (the iOS app uses 0). SAIC binds push delivery to whichever
# session logged in last with such a deviceId. Each regional app has its own
# suffix, captured from its login request:
#   EU app (com.saicmotor.iov.europe): ``europecar`` (Nov 2026)
#   AU/NZ app (com.saicmotor.iov.au 2.2.9): ``au`` (Dec 2026; pushes confirmed)
PUSH_DEVICE_ID_SUFFIX = "europecar"
PUSH_DEVICE_ID_SUFFIX_AU = "au"

# Suffix for each SAIC region code whose app is known. Other regions get the
# EU app's, which is what they had before.
REGION_DEVICE_ID_SUFFIXES = {
    "eu": PUSH_DEVICE_ID_SUFFIX,
    "au": PUSH_DEVICE_ID_SUFFIX_AU,
}


def region_device_id_suffix(region: str | None) -> str:
    """Return the known deviceId suffix for a SAIC region code (else the EU one)."""
    return REGION_DEVICE_ID_SUFFIXES.get(
        (region or "").strip().lower(), PUSH_DEVICE_ID_SUFFIX
    )


def push_device_id_suffix(suffix: str | None, region: str | None = None) -> str:
    """Return the deviceId suffix to log in with.

    ``suffix`` if usable (an explicit override, e.g. for testing another
    region's app); otherwise the region's own suffix
    (``region_device_id_suffix``). Spaces are dropped; a value containing
    ``#`` (the separator) or nothing usable counts as not set.
    """
    value = "".join((suffix or "").split())
    if not value or "#" in value:
        return region_device_id_suffix(region)
    return value


PUSH_DEVICE_TYPE = "1"
