from __future__ import annotations

from typing import Any

from saic_ismart_client_ng.login_format import login_format_for

MG_EU_BASE_URI = "https://gateway-mg-eu.soimt.com/api.app/v1/"
MG_AU_BASE_URI = "https://gateway-mg-au.soimt.com/api.app/v1/"
MG_TR_BASE_URI = "https://gateway-mg-tr.soimt.com/api.app/v1/"
MG_TH_BASE_URI = "https://gateway-mg-th.soimt.com/api.app/v1/"
MG_BR_BASE_URI = "https://gateway-mg-br.soimt.com/api.app/v1/"
# From MG's own country lookup (opt-svc.soimt.com config/app, Dec 2026).
MG_IL_BASE_URI = "https://gateway-mg-il.soimt.com/api.app/v1/"
MG_MX_BASE_URI = "https://gateway-mg-use.soimt.com/api.app/v1/"
MG_GCC_BASE_URI = "https://gateway-mg-gcc.soimt.com/api.app/v1/"
MG_ZA_BASE_URI = "https://gateway-mg-za.soimt.com/api.app/v1/"
MG_ID_BASE_URI = "https://gateway-mg-id.soimt.com/api.app/v1/"
MAXUS_EU_BASE_URI = "https://gateway-maxus-eu.soimt.com/api.app/v1/"
MAXUS_EU_TENANT_ID = "590224"
MAXUS_EU_DEVICE_APP_ID = "com.saicmaxus.ismarteu"


class SaicApiConfiguration:  # pylint: disable=too-many-public-methods
    # pylint: disable=too-many-positional-arguments
    def __init__(
        self,
        username: str,
        password: str,
        username_is_email: bool = True,
        phone_country_code: str | None = None,
        base_uri: str = MG_EU_BASE_URI,
        tenant_id: str = "459771",
        region: str = "eu",
        sms_delivery_delay: float = 3.0,
        read_timeout: float = 5.0,
        device_app_id: str | None = None,
        *,
        push_token: str | None = None,
        push_device_suffix: str | None = None,
    ) -> None:
        self.__username = username
        self.__password = password
        self.__username_is_email = username_is_email
        self.__phone_country_code = phone_country_code
        self.__base_uri = base_uri
        self.__tenant_id = tenant_id
        self.__region = region
        self.__sms_delivery_delay = sms_delivery_delay
        self.__read_timeout = read_timeout
        # None for the region app's own (the EU app's, except in Thailand).
        self.__device_app_id = (
            device_app_id or login_format_for(region, tenant_id).device_app_id
        )
        self.__push_token = push_token
        # What follows ``###`` in the deviceId when logging in with a push
        # token; None for the EU app's ``europecar`` (see push_binding).
        self.__push_device_suffix = push_device_suffix

    @classmethod
    def mg_eu(cls, username: str, password: str, **kwargs: Any) -> SaicApiConfiguration:
        """Build the configuration for MG iSMART in Europe (the defaults)."""
        kwargs.setdefault("base_uri", MG_EU_BASE_URI)
        kwargs.setdefault("region", "eu")
        return cls(username, password, **kwargs)

    @classmethod
    def mg_au(cls, username: str, password: str, **kwargs: Any) -> SaicApiConfiguration:
        """Build the configuration for MG iSMART in Australia and New Zealand."""
        kwargs.setdefault("base_uri", MG_AU_BASE_URI)
        kwargs.setdefault("region", "au")
        return cls(username, password, **kwargs)

    @classmethod
    def mg_tr(cls, username: str, password: str, **kwargs: Any) -> SaicApiConfiguration:
        """Build the configuration for MG iSMART in Türkiye."""
        kwargs.setdefault("base_uri", MG_TR_BASE_URI)
        kwargs.setdefault("region", "tr")
        return cls(username, password, **kwargs)

    @classmethod
    def mg_th(cls, username: str, password: str, **kwargs: Any) -> SaicApiConfiguration:
        """Build the configuration for MG iSMART in Thailand.

        The app only logs in with a phone number: pass
        ``username_is_email=False`` and ``phone_country_code="66"``.
        """
        kwargs.setdefault("base_uri", MG_TH_BASE_URI)
        kwargs.setdefault("region", "th")
        return cls(username, password, **kwargs)

    @classmethod
    def mg_br(cls, username: str, password: str, **kwargs: Any) -> SaicApiConfiguration:
        """Build the configuration for MG iSMART in Brazil (the "MG i-SMART LATAM" app)."""
        kwargs.setdefault("base_uri", MG_BR_BASE_URI)
        kwargs.setdefault("region", "br")
        return cls(username, password, **kwargs)

    @classmethod
    def mg_il(cls, username: str, password: str, **kwargs: Any) -> SaicApiConfiguration:
        """Build the configuration for MG iSMART in Israel."""
        kwargs.setdefault("base_uri", MG_IL_BASE_URI)
        kwargs.setdefault("region", "il")
        return cls(username, password, **kwargs)

    @classmethod
    def mg_mx(cls, username: str, password: str, **kwargs: Any) -> SaicApiConfiguration:
        """Build the configuration for MG iSMART in Mexico."""
        kwargs.setdefault("base_uri", MG_MX_BASE_URI)
        kwargs.setdefault("region", "use")
        return cls(username, password, **kwargs)

    @classmethod
    def mg_gcc(
        cls, username: str, password: str, **kwargs: Any
    ) -> SaicApiConfiguration:
        """Build the configuration for MG iSMART in the Middle East and North Africa."""
        kwargs.setdefault("base_uri", MG_GCC_BASE_URI)
        kwargs.setdefault("region", "gcc")
        return cls(username, password, **kwargs)

    @classmethod
    def mg_za(cls, username: str, password: str, **kwargs: Any) -> SaicApiConfiguration:
        """Build the configuration for MG iSMART in southern and eastern Africa."""
        kwargs.setdefault("base_uri", MG_ZA_BASE_URI)
        kwargs.setdefault("region", "za")
        return cls(username, password, **kwargs)

    @classmethod
    def mg_id(cls, username: str, password: str, **kwargs: Any) -> SaicApiConfiguration:
        """Build the configuration for MG iSMART in Indonesia."""
        kwargs.setdefault("base_uri", MG_ID_BASE_URI)
        kwargs.setdefault("region", "id")
        return cls(username, password, **kwargs)

    @classmethod
    def maxus_eu(
        cls,
        username: str,
        password: str,
        **kwargs: Any,
    ) -> SaicApiConfiguration:
        """Build the configuration for the MAXUS Europe app (com.saicmaxus.ismarteu).

        base_uri, tenant_id and the app id (the deviceId suffix) are confirmed by a
        live traffic capture. The app does not send a REGION header on login, so
        the region keeps the MG EU default.
        """
        kwargs.setdefault("base_uri", MAXUS_EU_BASE_URI)
        kwargs.setdefault("tenant_id", MAXUS_EU_TENANT_ID)
        kwargs.setdefault("device_app_id", MAXUS_EU_DEVICE_APP_ID)
        return cls(username, password, **kwargs)

    @property
    def username(self) -> str:
        return self.__username

    @property
    def password(self) -> str:
        return self.__password

    @property
    def username_is_email(self) -> bool:
        return self.__username_is_email

    @property
    def phone_country_code(self) -> str | None:
        return self.__phone_country_code

    @property
    def base_uri(self) -> str:
        return self.__base_uri

    @property
    def tenant_id(self) -> str:
        return self.__tenant_id

    @property
    def region(self) -> str:
        return self.__region

    @property
    def sms_delivery_delay(self) -> float:
        return self.__sms_delivery_delay

    @property
    def read_timeout(self) -> float:
        return self.__read_timeout

    @property
    def device_app_id(self) -> str:
        return self.__device_app_id

    @property
    def push_token(self) -> str | None:
        """An FCM registration token to bind to the session at login.

        When set, login presents it the way the Android app does, so SAIC
        delivers real-time pushes to that registration. It can be changed at
        any time; the next login (including an automatic re-login) uses it.
        """
        return self.__push_token

    @push_token.setter
    def push_token(self, value: str | None) -> None:
        self.__push_token = value or None

    @property
    def push_device_suffix(self) -> str | None:
        return self.__push_device_suffix

    @push_device_suffix.setter
    def push_device_suffix(self, value: str | None) -> None:
        self.__push_device_suffix = value or None
