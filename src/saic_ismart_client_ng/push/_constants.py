"""Constants for the iSmart Firebase projects and the SAIC login binding.

The Firebase values are the public identifiers embedded in the iSmart Android
apps. They identify the app to Google so that a registration made by this
library is routed the same way as one made by the app. Each SAIC backend
sends its pushes through its own app's Firebase project, and Google only
delivers to a token registered under that project: a token from the EU app's
project never receives a push from the Australian backend (an MG4 in
Australia, Dec 2026: alerts reached the message queue and the iSmart AU app,
never the EU-registered token).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from saic_ismart_client_ng.push_binding import (
    MG_TENANT_ID,
    PUSH_DEVICE_ID_SUFFIX,
    PUSH_DEVICE_ID_SUFFIX_AU,
    PUSH_DEVICE_ID_SUFFIX_BR,
    PUSH_DEVICE_ID_SUFFIX_IL,
    PUSH_DEVICE_ID_SUFFIX_TH,
    PUSH_DEVICE_ID_SUFFIX_TR,
)

if TYPE_CHECKING:
    from saic_ismart_client_ng.model import SaicApiConfiguration


@dataclass(frozen=True)
class PushApp:
    """The Firebase identity of one iSmart Android app."""

    name: str
    project_id: str
    sender_id: str
    app_id: str
    api_key: str
    package: str
    cert_sha1: str  # SHA-1 of the app's signing certificate, upper-case hex
    version_code: str
    version_name: str
    # The suffix the app sends after ``###`` in its login deviceId.
    device_suffix: str = PUSH_DEVICE_ID_SUFFIX

    def __repr__(self) -> str:
        return f"PushApp({self.name!r}, project={self.project_id!r})"


# iSmart (EU): com.saicmotor.iov.europe, confirmed receiving pushes Nov 2026.
PUSH_APP_EU = PushApp(
    name="eu",
    project_id="mg-ismart-eu",
    sender_id="50558369982",
    app_id="1:50558369982:android:999349912069950645deef",
    api_key="AIzaSyAzY31EaV1F_jhstzcqkgcA3GfiGm0bMVA",
    package="com.saicmotor.iov.europe",
    cert_sha1="C833880727A139517CCC57F24B8EAB1710DC65AF",
    version_code="130",
    version_name="3.0.5",
    device_suffix=PUSH_DEVICE_ID_SUFFIX,
)

# MG iSmart (AU/NZ): com.saicmotor.iov.au 2.2.9 (80), from its APK (Dec 2026);
# the signing certificate matches the one APKPure lists for the app.
PUSH_APP_AU = PushApp(
    name="au",
    project_id="mg-ismart-au",
    sender_id="715882730607",
    app_id="1:715882730607:android:dd7682591a1de7b520699a",
    api_key="AIzaSyChGbaFaEXn7f23a3Jdqu-6P5B9ZkG1EHw",
    package="com.saicmotor.iov.au",
    cert_sha1="83F41B484D97CCFC139610928E83758E6A0A0C3A",
    version_code="80",
    version_name="2.2.9",
    device_suffix=PUSH_DEVICE_ID_SUFFIX_AU,  # captured from its login, Dec 2026
)

# MG i-SMART LATAM: com.saicmotor.iov.sa 3.0.5 (23), from its APK (Dec 2026).
# Serves the Brazilian backend (region "br"), which MG's own country lookup
# gives for most of Latin America. Pushes not yet confirmed on a car.
PUSH_APP_BR = PushApp(
    name="br",
    project_id="mg-ismart-latam-android",
    sender_id="695902297299",
    app_id="1:695902297299:android:5ee1f6762895bbb144c826",
    api_key="AIzaSyAPOqHvlRudOFmi9KxuilxX0b0OCQIimFg",
    package="com.saicmotor.iov.sa",
    cert_sha1="39D1D857F37FC87566FFB4F64E5B39F25AF55D57",
    version_code="23",
    version_name="3.0.5",
    device_suffix=PUSH_DEVICE_ID_SUFFIX_BR,  # captured from its login, Dec 2026
)

# MG iSMART (Israel): com.mgismart.israel 2.0.4 (21), from its APK (Dec 2026).
# Pushes not yet confirmed on a car.
PUSH_APP_IL = PushApp(
    name="il",
    project_id="mg-ismart-israel",
    sender_id="945627696796",
    app_id="1:945627696796:android:4c3e75cc62e5c8a0e92759",
    api_key="AIzaSyAsZR-U3anfUAtPn3IyBNjcUJglGAao3F8",
    package="com.mgismart.israel",
    cert_sha1="7833C94929F89E0E20FB3824DA81CAE820893108",
    version_code="21",
    version_name="2.0.4",
    device_suffix=PUSH_DEVICE_ID_SUFFIX_IL,  # captured from its login, Dec 2026
)

# MG iSMART (Turkey): com.mgismart.turkeyapp 2.0.3 (10), from its APK (Dec 2026).
# Pushes not yet confirmed on a car.
PUSH_APP_TR = PushApp(
    name="tr",
    project_id="mg-ismart-turkey",
    sender_id="672451647285",
    app_id="1:672451647285:android:060257e1a8f01de2989e7c",
    api_key="AIzaSyDg83kVvv1JZoItDFFgPMrtp6TohkwB-8o",
    package="com.mgismart.turkeyapp",
    cert_sha1="001A8F7A21654033B617980E703A3629CD2811D3",
    version_code="10",
    version_name="2.0.3",
    device_suffix=PUSH_DEVICE_ID_SUFFIX_TR,  # captured from its login, Dec 2026
)

# MG Thailand: com.saicmotor.ismartthai 2.0.6 (94), from its APK (Dec 2026).
# Pushes not yet confirmed on a car.
PUSH_APP_TH = PushApp(
    name="th",
    project_id="mg-thailand-e0ceb",
    sender_id="870733941442",
    app_id="1:870733941442:android:062c8502329626caa1895b",
    api_key="AIzaSyCRWSwEgB-rfgnzHOvf8N5JeT0cRKfEyqQ",
    package="com.saicmotor.ismartthai",
    cert_sha1="DD9E30C1EB0AA5A9BC34121604B78488D206FD48",
    version_code="94",
    version_name="2.0.6",
    device_suffix=PUSH_DEVICE_ID_SUFFIX_TH,  # captured from its login, Dec 2026
)

PUSH_APPS = {
    app.name: app
    for app in (
        PUSH_APP_EU,
        PUSH_APP_AU,
        PUSH_APP_BR,
        PUSH_APP_IL,
        PUSH_APP_TR,
        PUSH_APP_TH,
    )
}

# The MG app for each region code. PUSH_APPS is by app name, which is what saved
# credentials hold; Mexico (region "use") has its own server but uses the LATAM
# app (inferred: MG's country lookup gives it the same app number as Brazil).
REGION_PUSH_APPS = {**PUSH_APPS, "use": PUSH_APP_BR}

# Apps of other tenants (brands), by (tenant id, region code). None known yet:
# a MAXUS app (tenant 590224, region "eu") would go here once captured, so it
# doesn't get the MG EU app.
TENANT_PUSH_APPS: dict[tuple[str, str], PushApp] = {}


def push_app_for(region: str | None, tenant_id: str | None = None) -> PushApp:
    """Return the app whose Firebase project a SAIC backend pushes through.

    Looked up by tenant and region (``SaicApiConfiguration.tenant_id`` and
    ``.region``): a tenant's own app (``TENANT_PUSH_APPS``) wins, otherwise
    the MG app for the region (``REGION_PUSH_APPS``: EU, AU, BR, IL,
    TR, TH and Mexico). Every other region gets the EU app, which is what it had before.
    """
    key = (
        (tenant_id or "").strip() or MG_TENANT_ID,
        (region or "").strip().lower(),
    )
    if key in TENANT_PUSH_APPS:
        return TENANT_PUSH_APPS[key]
    return REGION_PUSH_APPS.get(key[1], PUSH_APP_EU)


def push_app_for_configuration(configuration: SaicApiConfiguration) -> PushApp:
    """``push_app_for`` for a login configuration (its region and tenant)."""
    return push_app_for(configuration.region, configuration.tenant_id)


def push_app_for_region(region: str | None) -> PushApp:
    """Return the MG app a SAIC backend region pushes through (see push_app_for)."""
    return push_app_for(region)


# --- The EU app's values by their old names (kept for compatibility) ---------
FCM_PROJECT_ID = PUSH_APP_EU.project_id
FCM_SENDER_ID = PUSH_APP_EU.sender_id
FCM_APP_ID = PUSH_APP_EU.app_id
FCM_API_KEY = PUSH_APP_EU.api_key
FCM_ANDROID_PACKAGE = PUSH_APP_EU.package
FCM_ANDROID_CERT_SHA1 = PUSH_APP_EU.cert_sha1

# --- Values the Firebase Android SDK sends alongside the above --------------
FIS_SDK_VERSION = "a:19.0.1"
FCM_CLIENT_LIBRARY = "fcm-25.0.1"
FCM_APP_VERSION_CODE = PUSH_APP_EU.version_code
FCM_APP_VERSION_NAME = PUSH_APP_EU.version_name
FCM_GMSV = "243816016"
FCM_OSV = "35"
FCM_TARGET_VER = "35"
FCM_PLATFORM = "0"
FIREBASE_APP_NAME = "[DEFAULT]"

# --- Endpoints ---------------------------------------------------------------
GCM_CHECKIN_URL = "https://android.clients.google.com/checkin"
GCM_REGISTER_URL = "https://android.clients.google.com/c2dm/register3"
# {project} is the app's Firebase project (see PushApp).
FIS_INSTALLATIONS_URL = (
    "https://firebaseinstallations.googleapis.com/v1/projects/{project}/installations"
)
FIS_AUTH_TOKEN_URL = FIS_INSTALLATIONS_URL + "/{fid}/authTokens:generate"
FIS_DELETE_URL = FIS_INSTALLATIONS_URL + "/{fid}"

MCS_HOST = "mtalk.google.com"
MCS_PORT = 5228

# The SAIC login binding (deviceId suffix and deviceType) is in
# saic_ismart_client_ng.push_binding so login works without protobuf installed.
