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
#   LATAM app (com.saicmotor.iov.sa 3.0.5): ``sacar`` (Dec 2026)
#   Israel app (com.mgismart.israel 2.0.4): ``israel`` (Dec 2026)
#   Turkey app (com.mgismart.turkeyapp 2.0.3): ``turkey`` (Dec 2026)
#   Thailand app (com.saicmotor.ismartthai 2.0.6): ``AndroidThaiBom3`` (Dec 2026)
PUSH_DEVICE_ID_SUFFIX = "europecar"
PUSH_DEVICE_ID_SUFFIX_AU = "au"
PUSH_DEVICE_ID_SUFFIX_BR = "sacar"
PUSH_DEVICE_ID_SUFFIX_IL = "israel"
PUSH_DEVICE_ID_SUFFIX_TR = "turkey"
PUSH_DEVICE_ID_SUFFIX_TH = "AndroidThaiBom3"

# The MG tenant (SaicApiConfiguration's default). Another brand's app on the
# same region, e.g. MAXUS Europe (tenant 590224, region "eu"), would be a
# different app, so apps are looked up by tenant as well as region.
MG_TENANT_ID = "459771"

# Suffix for each SAIC region code whose MG app is known. Other regions get the
# EU app's, which is what they had before.
REGION_DEVICE_ID_SUFFIXES = {
    "eu": PUSH_DEVICE_ID_SUFFIX,
    "au": PUSH_DEVICE_ID_SUFFIX_AU,
    "br": PUSH_DEVICE_ID_SUFFIX_BR,
    "il": PUSH_DEVICE_ID_SUFFIX_IL,
    "tr": PUSH_DEVICE_ID_SUFFIX_TR,
    "th": PUSH_DEVICE_ID_SUFFIX_TH,
    # Mexico has its own server, but MG's country lookup gives it the same app
    # number as Brazil (3). Inferred from that; not captured.
    "use": PUSH_DEVICE_ID_SUFFIX_BR,
}

# Suffix by (tenant id, region code), for apps of other tenants (brands). None
# known yet: a MAXUS app's would go here once captured.
TENANT_DEVICE_ID_SUFFIXES: dict[tuple[str, str], str] = {}


def _norm_region(region: str | None) -> str:
    return (region or "").strip().lower()


def _norm_tenant(tenant_id: str | None) -> str:
    return (tenant_id or "").strip() or MG_TENANT_ID


def region_device_id_suffix(region: str | None, tenant_id: str | None = None) -> str:
    """Return the known deviceId suffix for a region (and tenant), else the EU one.

    A tenant's own entry (``TENANT_DEVICE_ID_SUFFIXES``) wins; otherwise the MG
    app's for the region.
    """
    key = (_norm_tenant(tenant_id), _norm_region(region))
    if key in TENANT_DEVICE_ID_SUFFIXES:
        return TENANT_DEVICE_ID_SUFFIXES[key]
    return REGION_DEVICE_ID_SUFFIXES.get(key[1], PUSH_DEVICE_ID_SUFFIX)


def push_device_id_suffix(
    suffix: str | None, region: str | None = None, tenant_id: str | None = None
) -> str:
    """Return the deviceId suffix to log in with.

    ``suffix`` if usable (an explicit override, e.g. for testing another
    region's app); otherwise the app's own (``region_device_id_suffix``).
    Spaces are dropped; a value containing ``#`` (the separator) or nothing
    usable counts as not set.
    """
    value = "".join((suffix or "").split())
    if not value or "#" in value:
        return region_device_id_suffix(region, tenant_id)
    return value


PUSH_DEVICE_TYPE = "1"
