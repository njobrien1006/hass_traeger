"""Fixtures for testing."""

import copy
import json
import logging

import pytest
from aiointercept import CallbackResult, aiointercept
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.util.unit_system import US_CUSTOMARY_SYSTEM
from pytest_homeassistant.common import MockConfigEntry
from pytest_homeassistant.syrupy import HomeAssistantSnapshotExtension
from syrupy.assertion import SnapshotAssertion

from custom_components.traeger.const import (
    CONF_OPT_MOBILE_APP,
    CONF_PASSWORD,
    CONF_USERNAME,
    DOMAIN,
)
from custom_components.traeger.traeger import Traeger as TraegerTestClient

from .zzMockResp import api_mqtt, api_token, api_user_self

_LOGGER: logging.Logger = logging.getLogger(__package__)

# The MQTT port we will use instead of 443
MQTTPORT = 4443


# pylint: disable=unused-argument,too-many-arguments,too-many-positional-arguments,redefined-outer-name,invalid-name
@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):  # pylint: disable=unused-argument
    """Enable Custom Integrations"""
    yield


@pytest.fixture
def snapshot(snapshot: SnapshotAssertion) -> SnapshotAssertion:
    """Return snapshot assertion fixture with the Home Assistant extension."""
    return snapshot.use_extension(HomeAssistantSnapshotExtension)


@pytest.fixture(autouse=True)
def allowed_hosts(socket_enabled):
    """Allows aiointercept to spin up its local loopback server safely"""
    pass  # pylint: disable=unnecessary-pass


@pytest.fixture(autouse=True)
def enable_component_debug_logging():
    """
    Expose debug logging for the component under test.
    Supress debug logging for other components to reduce test output noise.
    """
    logging.getLogger("custom_components.traeger").setLevel(logging.DEBUG)

    logging.getLogger("aiohttp.access").setLevel(logging.WARNING)
    logging.getLogger("asyncio").setLevel(logging.WARNING)
    logging.getLogger("homeassistant.components.sensor").setLevel(logging.WARNING)
    logging.getLogger("homeassistant.core").setLevel(logging.WARNING)
    logging.getLogger("homeassistant.helpers.entity_registry").setLevel(logging.WARNING)
    logging.getLogger("homeassistant.helpers.storage").setLevel(logging.WARNING)

@pytest.fixture
async def http():
    """Fixture to mock `aiohttp` requests."""
    async with aiointercept(mock_external_urls=True) as mock:

        def ha_noti_callback(url, **kwargs):
            """Setup API Callbacks"""
            _LOGGER.info(
                "Was at conftest callbacks\n%s\n%s",
                url,
                json.dumps(kwargs["json"], indent=4),
            )
            return CallbackResult(status=200, payload={})
        mock.post(
            "https://mobile-apps.home-assistant.io/api/sendPushNotification",
            callback=ha_noti_callback,
            repeat=True,
        )

        def ha_token_callback(url, **kwargs):
            """Setup API Callbacks"""
            _LOGGER.info(
                "Was at token callbacks\n%s\n%s",
                url,
                json.dumps(kwargs["json"], indent=4),
            )
            resp = copy.deepcopy(api_token["resp"])
            if str(url).rsplit("/", 1)[-1] == "refresh":
                assert "refreshToken" in kwargs["json"]
                resp.pop("refreshToken", None)
            return CallbackResult(status=200, payload=resp)
        mock.post(api_token["url"], callback=ha_token_callback, repeat=True)
        mock.post(f"{api_token["url"]}/refresh", callback=ha_token_callback, repeat=True)

        def ha_user_callback(url, **kwargs):
            """Setup API Callbacks"""
            _LOGGER.info(
                "Was at user callbacks\n%s\n%s",
                url,
                json.dumps(kwargs["json"], indent=4),
            )
            return CallbackResult(status=200, payload=api_user_self["resp"])
        mock.get(api_user_self["url"], callback=ha_user_callback, repeat=True)

        def ha_mqtt_callback(url, **kwargs):
            """Setup API Callbacks"""
            _LOGGER.info(
                "Was at mqtt callbacks\n%s\n%s",
                url,
                json.dumps(kwargs["json"], indent=4),
            )
            return CallbackResult(status=200, payload=api_mqtt["resp"])
        mock.post(api_mqtt["url"], callback=ha_mqtt_callback, repeat=True)

        # cmd API handled in tests as they are variable.
        # mock.post(api_commands['url'], payload=api_commands['resp'], repeat=True)
        # mock.post(api_commands['urlg2'], payload=api_commands['resp'], repeat=True)
        yield mock


@pytest.fixture
async def traeger_client(hass: HomeAssistant, http: aiointercept) -> TraegerTestClient:
    """Traeger Test Client"""
    session = async_get_clientsession(hass)
    api = {
        "username": "johnytraeger@traeger.com",
        "password": "johnytraeger'spassword",
        "api_token": "",
        "api_expires": 0,
        "api_refresh": "",
        "grills": []
    }
    client = TraegerTestClient(hass, session, api)
    return client


@pytest.fixture
async def mobile_app(hass: HomeAssistant) -> list[str]:
    """HASS Add Mobile Apps"""

    mobile_app = []
    registry = dr.async_get(hass)

    # Android Entry
    entry = MockConfigEntry(
        domain="mobile_app",
        title="Johny's Android",
        data={
            "app_id": "io.homeassistant.companion.android",
            "app_data": {
                "push_token": "142CharToken",
                "push_url": "https://mobile-apps.home-assistant.io/api/sendPushNotification",
            },
            "app_name": "Home Assistant Companion",
            "app_version": "2026.8.0",
            "device_name": "Android Phone",
            "device_id": "mock_Android",
            "manufacturer": "Google",
            "model": "Pixel",
            "os_name": "Android",
            "os_version": "14",
            "supports_encryption": False,
            "user_id": "32CharUserUUID",
            "webhook_id": "mock_webhook_android",
        },
    )
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    devices = dr.async_entries_for_config_entry(registry, entry.entry_id)
    if len(devices):
        mobile_app.append(devices[0].id)

    # iPhone Entry
    entry = MockConfigEntry(
        domain="mobile_app",
        title="Johny's iPhone",
        data={
            "app_id": "io.homeassistant.companion.iphone",
            "app_data": {
                "push_token": "142CharToken",
                "push_url": "https://mobile-apps.home-assistant.io/api/sendPushNotification",
            },
            "app_name": "Home Assistant Companion",
            "app_version": "2026.8.0",
            "device_name": "iPhone",
            "device_id": "mock_iPhone",
            "manufacturer": "Apple",
            "model": "iPhone17,1",
            "os_name": "iOS",
            "os_version": "26.6",
            "supports_encryption": False,
            "user_id": "32CharUserUUID",
            "webhook_id": "mock_webhook_iphone",
        },
    )
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    devices = dr.async_entries_for_config_entry(registry, entry.entry_id)
    if len(devices):
        mobile_app.append(devices[0].id)

    yield mobile_app


@pytest.fixture
async def mock_config_entry(
    hass: HomeAssistant,
    traeger_client: TraegerTestClient,
    http: aiointercept,
    caplog: pytest.LogCaptureFixture,
) -> MockConfigEntry:
    """HASS Mock Config Entry"""
    hass.config.units = US_CUSTOMARY_SYSTEM

    entry = MockConfigEntry(
        domain=DOMAIN,
        data={
            CONF_USERNAME: "johnytraeger@traeger.com",
            CONF_PASSWORD: "johnytraeger'spassword",
        },
    )
    hass.data[DOMAIN] = {entry.entry_id: traeger_client}
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    hass_traeger_client = hass.data[DOMAIN][entry.entry_id]
    # Start with pending task cancelled.
    await hass_traeger_client.kill()
    await hass_traeger_client.get_entities()

    yield entry

    await hass_traeger_client.kill()


@pytest.fixture
async def mock_config_entry_mobile_app(
    hass: HomeAssistant,
    traeger_client: TraegerTestClient,
    http: aiointercept,
    caplog: pytest.LogCaptureFixture,
    mobile_app: list[str],
) -> MockConfigEntry:
    """HASS Mock Config Entry"""
    hass.config.units = US_CUSTOMARY_SYSTEM

    entry = MockConfigEntry(
        domain=DOMAIN,
        data={
            CONF_USERNAME: "johnytraeger@traeger.com",
            CONF_PASSWORD: "johnytraeger'spassword",
            CONF_OPT_MOBILE_APP: mobile_app
        },
    )
    hass.data[DOMAIN] = {entry.entry_id: traeger_client}
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    hass_traeger_client = hass.data[DOMAIN][entry.entry_id]
    # Start with pending task cancelled.
    await hass_traeger_client.kill()
    await hass_traeger_client.get_entities()

    yield entry

    await hass_traeger_client.kill()
