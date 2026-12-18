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

from saic_ismart_client_ng.push_binding import (
    PUSH_DEVICE_ID_SUFFIX,
    PUSH_DEVICE_ID_SUFFIX_AU,
)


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

PUSH_APPS = {app.name: app for app in (PUSH_APP_EU, PUSH_APP_AU)}


def push_app_for_region(region: str | None) -> PushApp:
    """Return the app whose Firebase project a SAIC backend region pushes through.

    ``region`` is the SAIC region code (``SaicApiConfiguration.region``).
    Only the EU and AU apps are known; every other region gets the EU app,
    which is what it had before.
    """
    return PUSH_APPS.get((region or "").strip().lower(), PUSH_APP_EU)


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
