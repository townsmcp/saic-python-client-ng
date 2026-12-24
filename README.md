# SAIC Python client library

## About

A Python package for interacting with the MG iSmart API.

MG iSmart is the connectivity system in your MG car (MG5 MG4, ZS, MGS5, MGS6 ...).

Presets are classmethods on `SaicApiConfiguration`. Each takes `(username, password, **overrides)`.

| Preset | `base_uri` | `region` | `tenant_id` | `device_app_id` |
|---|---|---|---|---|
| `mg_eu()` | `https://gateway-mg-eu.soimt.com/api.app/v1/` | `eu` | `459771` | `com.saicmotor.europecar` |
| `mg_au()` | `https://gateway-mg-au.soimt.com/api.app/v1/` | `au` | `459771` | `com.saicmotor.europecar` |
| `mg_tr()` | `https://gateway-mg-tr.soimt.com/api.app/v1/` | `tr` | `459771` | `com.saicmotor.europecar` |
| `mg_th()` | `https://gateway-mg-th.soimt.com/api.app/v1/` | `th` | `459771` | `com.saicmotor.ismartthai` |
| `mg_br()` | `https://gateway-mg-br.soimt.com/api.app/v1/` | `br` | `459771` | `com.saicmotor.europecar` |
| `mg_il()` | `https://gateway-mg-il.soimt.com/api.app/v1/` | `il` | `459771` | `com.saicmotor.europecar` |
| `mg_mx()` | `https://gateway-mg-use.soimt.com/api.app/v1/` | `use` | `459771` | `com.saicmotor.europecar` |
| `mg_gcc()` | `https://gateway-mg-gcc.soimt.com/api.app/v1/` | `gcc` | `459771` | `com.saicmotor.europecar` |
| `mg_za()` | `https://gateway-mg-za.soimt.com/api.app/v1/` | `za` | `459771` | `com.saicmotor.europecar` |
| `mg_id()` | `https://gateway-mg-id.soimt.com/api.app/v1/` | `id` | `459771` | `com.saicmotor.europecar` |
| `maxus_eu()` | `https://gateway-maxus-eu.soimt.com/api.app/v1/` | `eu` | `590224` | `com.saicmaxus.ismarteu` |

The `mg_il()`, `mg_mx()`, `mg_gcc()`, `mg_za()` and `mg_id()` servers come from MG's own country lookup (December 2026). Mexico, the Gulf, southern Africa and Indonesia haven't been tested with a real account yet. `mg_br()` also serves most of Latin America, `mg_gcc()` the Middle East and North Africa, and `mg_za()` southern and eastern Africa.

Thailand logs in differently from the other regions, and from 0.15.0 the library handles that for region `th`: the Thai app's own login header, the password in base64 instead of SHA-1, and phone numbers sent with their leading 0. The app only logs in with a phone number:

```python
config = SaicApiConfiguration.mg_th(
    "0812345678", "password", username_is_email=False, phone_country_code="66"
)
```

This matches a login captured from the Thai app (December 2026), but hasn't been tested with a real account yet.

MAXUS Europe vehicles use the same API. The `maxus_eu()` values were confirmed by a live traffic capture of the MAXUS app.

Supported functionality (partial list, check the code for more)

* login
* set alarm switches
* get message list
* get vehicle status
* get cached vehicle status (SAIC's stored copy; does not wake the car). `raw_data` holds the reply as SAIC sent it, including fields this library doesn't know yet
* get charging status
* lock vehicle
* unlock vehicle
* unlock the tailgate (releases the latch), or open and close a power tailgate
* door windows: close, ventilate (open a few centimetres) or fully open
* start rear window heating
* stop rear window heating
* remote climate
* heated seats: each seat on its own, front and rear, plus rear seat status
* heated steering wheel


## Push notifications

The optional `saic_ismart_client_ng.push` package receives SAIC's real-time
notifications (vehicle started, charging finished, ...) instead of polling the
message queue. Install it with `pip install "mg-saic-client[push]"`.

It registers as an Android device with Google, keeps a connection to Google's
push servers open, and binds that registration to your SAIC session at login:

```python
from saic_ismart_client_ng import SaicApi
from saic_ismart_client_ng.model import SaicApiConfiguration
from saic_ismart_client_ng.push import PushMessage, SaicPushClient


async def on_push(message: PushMessage) -> None:
    if message.is_vehicle_start:
        print("Car started:", message.vin, message.sent_at)


push = SaicPushClient(on_message=on_push)
credentials = await push.start()  # registers on first use; keep `credentials` to reuse

config = SaicApiConfiguration("user@example.com", "password", push_token=credentials.token)
api = SaicApi(config)
await api.login()  # SAIC now sends pushes for this account to `push`
```

Each SAIC backend sends its pushes through its own iSmart app's Firebase
project, and Google only delivers to a registration made under that project.
Pass the app for the account's login setup, which looks at its region and
tenant (from 0.12.0; `push_app_for_region(region)` still works):

```python
from saic_ismart_client_ng.push import push_app_for_configuration

push = SaicPushClient(on_message=on_push, push_app=push_app_for_configuration(config))
```

The EU app (`mg-ismart-eu`) is the default. The AU/NZ app (`mg-ismart-au`,
region `au`) is confirmed working (Dec 2026). From 0.13.0 the Latin America app
(`mg-ismart-latam-android`, region `br`) and the Israel app (`mg-ismart-israel`,
region `il`) are included, not yet confirmed on a car, and from 0.14.0 Mexico
(region `use`) uses the Latin America app. From 0.15.0 the Turkey app
(`mg-ismart-turkey`, region `tr`) and the Thailand app (`mg-thailand-e0ceb`,
region `th`) are included too, also not yet confirmed on a car. Other regions
get the EU app.
Saved credentials registered under a different app are replaced at `start()`;
log in again with the new `push_token`.

The deviceId sent at login ends with the region app's own suffix, as captured
from each app's login: `###europecar` for the EU app, `###au` for AU/NZ,
`###sacar` for Latin America, `###israel` for Israel, `###turkey` for Turkey
and `###AndroidThaiBom3` for Thailand. It is chosen from
`SaicApiConfiguration.region` and `.tenant_id` (so
another brand on the same region, such as MAXUS Europe, can get its own app
once captured), and can be overridden with
`SaicApiConfiguration(..., push_device_suffix="...")`, for example to try
another region's app. Without a push token, login sends upstream's
`device_app_id` as before.

Things worth knowing:

* SAIC allows one session per account, and push follows the most recent login.
  Logging in anywhere else (including the phone app) moves pushes there. Use a
  separate account for the integration.
* A registration that has been in use for several days can stop receiving
  vehicle pushes while still looking healthy. `SaicPushClient.renew()` swaps in
  a fresh identity; log in again with the new `push_token` afterwards.
* Every message is acknowledged to Google, and `persistent_ids` can be saved
  between runs so a restart does not see old messages again. Google keeps
  undelivered messages for up to 28 days, so check `PushMessage.age_seconds()`
  before acting on one.
* A connected client does not prove pushes are arriving. Keep polling as a
  slow fallback.
* If Google refuses the login several times in a row, `credentials_rejected`
  becomes true (and `on_credentials_rejected` fires once). Call `renew()` and
  log in to SAIC again with the new token. Plain network failures do not count.

### Notification switches

The notifications in the app (Vehicle Fault, Vehicle Start, ...) are switches on
the vehicle. SAIC seems to start sending some messages, finished charging among
them, only when a switch changes from off to on, not when it is already on.
`rearm_alarm_switches` does what unticking and re-ticking in the app does:

```python
results = await api.rearm_alarm_switches(vin, pause=10)  # Fault and Start by default
for result in results:
    print(result.alarm_type, result.off_confirmed, result.on_confirmed)
```

Each type is sent as its own request, with a read-back after each change. The
switch is always turned back on, even if something fails in between.
`set_alarm_switches(types, vin, enabled=False)` turns types off directly.

## Errors

Every error is a `SaicApiException` (or a subclass). Besides the message text, it carries SAIC's reply as separate values, so you don't need to parse the text:

* `return_code`: SAIC's numeric code (see `SaicReturnCode`), or `None`
* `saic_message`: the message on its own
* checks for the common cases: `is_vehicle_unreachable` (code 4), `is_request_rejected` (code 8), `is_vehicle_not_locked`, `is_logged_out` and `is_unexpected_failure`

## Prerequisites

You have an iSMART account (can be created in the iSMART app)

## Errors

Every error is a `SaicApiException` (or a subclass). Besides the message text, it carries SAIC's reply as separate values, so you don't need to parse the text:

* `return_code`: SAIC's numeric code (see `SaicReturnCode`), or `None`
* `saic_message`: the message on its own
* checks for the common cases: `is_vehicle_unreachable` (code 4), `is_request_rejected` (code 8), `is_vehicle_not_locked`, `is_logged_out` and `is_unexpected_failure`

## Credit

This is a maintained fork of [SAIC-iSmart-API/saic-python-client-ng](https://github.com/SAIC-iSmart-API/saic-python-client-ng) by Giovanni Condello, used by the [mg-saic-ha](https://github.com/townsmcp/mg-saic-ha) Home Assistant integration. It's kept in line with upstream (0.12.0 matches upstream 0.16.2) and adds real-time push. The Thai login builds on work by Tan Suwandecha ([upstream #72](https://github.com/SAIC-iSmart-API/saic-python-client-ng/pull/72)). Licensed under MIT; see [LICENSE](LICENSE).
