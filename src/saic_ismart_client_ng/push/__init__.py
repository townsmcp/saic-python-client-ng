"""Real-time push notifications from SAIC's iSmart backend.

Requires the optional ``protobuf`` dependency: ``pip install mg-saic-client[push]``.
"""

from __future__ import annotations

from ._constants import (
    PUSH_APP_AU,
    PUSH_APP_BR,
    PUSH_APP_EU,
    PUSH_APP_IL,
    PUSH_APP_TH,
    PUSH_APP_TR,
    PUSH_APPS,
    REGION_PUSH_APPS,
    TENANT_PUSH_APPS,
    PushApp,
    push_app_for,
    push_app_for_configuration,
    push_app_for_region,
)
from .client import PushState, SaicPushClient
from .mcs import McsClient, McsMessage
from .messages import (
    MESSAGE_TYPE_FINISH_CHARGING,
    MESSAGE_TYPE_VEHICLE_START,
    PushMessage,
)
from .register import PushCredentials, PushRegistrationError

__all__ = [
    "MESSAGE_TYPE_FINISH_CHARGING",
    "MESSAGE_TYPE_VEHICLE_START",
    "PUSH_APPS",
    "PUSH_APP_AU",
    "PUSH_APP_BR",
    "PUSH_APP_EU",
    "PUSH_APP_IL",
    "PUSH_APP_TH",
    "PUSH_APP_TR",
    "REGION_PUSH_APPS",
    "TENANT_PUSH_APPS",
    "McsClient",
    "McsMessage",
    "PushApp",
    "PushCredentials",
    "PushMessage",
    "PushRegistrationError",
    "PushState",
    "SaicPushClient",
    "push_app_for",
    "push_app_for_configuration",
    "push_app_for_region",
]
