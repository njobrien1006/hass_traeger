"""Error and edge paths of the Traeger client and helpers."""

import logging
import time
from unittest.mock import MagicMock

import async_timeout
import pytest
from aiointercept import aiointercept
from homeassistant.core import HomeAssistant
from pytest_homeassistant.common import async_mock_service

from custom_components.traeger import traeger as traeger_module
from custom_components.traeger.utils import call_service_async_set_switch

from .conftest import TraegerTestClient
from .zzMockResp import api_mqtt, api_user_self, mqtt_msg

# pylint: disable=protected-access


def _valid_token(traeger_client: TraegerTestClient) -> None:
    """Give the client a token that needs no refresh."""
    traeger_client.api["api_token"] = "token"
    traeger_client.api["api_expires"] = time.time() + 86400


# api_wrapper


async def test_api_wrapper_connection_error(
    traeger_client: TraegerTestClient,
    http: aiointercept,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """A connection error returns {} and is logged."""
    http.clear()
    http.get(api_user_self["url"], exception=True)

    assert await traeger_client.api_wrapper("get", api_user_self["url"]) == {}
    assert "Error fetching information from" in caplog.text


class _FailingRequest:  # pylint: disable=too-few-public-methods
    """Request library whose calls raise an unexpected error."""

    async def get(self, url, **kwargs):  # pylint: disable=unused-argument
        """Raise on every request."""
        raise RuntimeError("boom")


async def test_api_wrapper_unexpected_error(
    hass: HomeAssistant,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """An unexpected error returns {} and is logged."""
    traeger_client = TraegerTestClient(hass, _FailingRequest(), {})

    assert await traeger_client.api_wrapper("get", api_user_self["url"]) == {}
    assert "Something really wrong happend! - boom" in caplog.text


# refresh_mqtt_url


async def test_refresh_mqtt_url_still_valid(
    traeger_client: TraegerTestClient,
    http: aiointercept,
) -> None:
    """A URL with time left is kept, with no API request."""
    http.clear()  # Any request would now fail.
    _valid_token(traeger_client)
    traeger_client.api["mqtt_url"] = "wss://example/mqtt"
    traeger_client.api["mqtt_url_expires"] = time.time() + 3600
    apicalls = traeger_client.apicalls

    assert await traeger_client.refresh_mqtt_url()
    assert traeger_client.apicalls == apicalls
    assert traeger_client.api["mqtt_url"] == "wss://example/mqtt"


async def test_refresh_mqtt_url_not_an_object(
    traeger_client: TraegerTestClient,
    http: aiointercept,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """A JSON array instead of an object fails the refresh."""
    http.clear()
    http.post(api_mqtt["url"], payload=[])
    _valid_token(traeger_client)

    assert not await traeger_client.refresh_mqtt_url()
    assert "Other Error Failed to Parse MQTT URL" in caplog.text
    assert traeger_client.api["mqtt_url"] == ""


# Main loop


async def test_main_without_grills(
    traeger_client: TraegerTestClient,
    http: aiointercept,
) -> None:
    """main() does nothing when the account has no grills."""
    http.clear()  # Any request would now fail.
    traeger_client.grills = []

    await traeger_client.main()

    assert traeger_client.apicalls == 0
    assert traeger_client.loop_task is None


async def test_await_subscribed_timeout(
    traeger_client: TraegerTestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """When MQTT never subscribes, the URL is marked expired so main() gets a new one."""
    real_timeout = async_timeout.timeout
    monkeypatch.setattr(async_timeout, "timeout", lambda delay: real_timeout(0.2))
    traeger_client.api["mqtt_url_expires"] = time.time() + 3600
    assert traeger_client.mqtt_client.state != 5

    assert not await traeger_client._Traeger__await_mqtt_subscribed()
    assert traeger_client.api["mqtt_url_expires"] <= time.time()


# Grill data lookups


def test_get_details_for_accessory_missing(
    traeger_client: TraegerTestClient,
) -> None:
    """Unknown grills and unknown accessories return None."""
    assert traeger_client.get_details_for_accessory("0123456789ab", "p0") is None

    traeger_client.mqtt_client.grills_status["0123456789ab"] = mqtt_msg
    assert traeger_client.get_details_for_accessory("0123456789ab", "nope") is None


# MQTT client callbacks


def test_mqtt_callbacks_at_info_level(hass: HomeAssistant) -> None:
    """on_disconnect is registered at every log level; socket logging only at DEBUG."""
    logger = logging.getLogger("custom_components.traeger")
    level = logger.level
    logger.setLevel(logging.INFO)
    try:
        mqtt_client = traeger_module.TraegerMQTTClient(hass, lambda grill_id: None)
    finally:
        logger.setLevel(level)

    paho = mqtt_client.mqtt_client
    assert paho.on_disconnect is not None
    assert paho.on_socket_close is None
    assert paho.on_socket_unregister_write is None


def test_mqtt_onconnect_fail(traeger_client: TraegerTestClient) -> None:
    """A failed connect sets state 2 (ConnectFail)."""
    traeger_client.mqtt_client._mqtt_onconnect_fail(None, None)
    assert traeger_client.mqtt_client.state == 2


def test_mqtt_onconnect_without_grills(traeger_client: TraegerTestClient) -> None:
    """With no grills there is nothing to subscribe to; state stays 3 (Connected)."""
    paho = MagicMock()
    traeger_client.mqtt_client._grills = []

    traeger_client.mqtt_client._mqtt_onconnect(paho, None, None, 0, None)

    assert traeger_client.mqtt_client.state == 3
    paho.subscribe.assert_not_called()


# utils


@pytest.mark.parametrize(
    "mode, service",
    [(0, "turn_off"), (1, "turn_on"), ("turn_on", "turn_on"), ("turn_off", "turn_off")],
)
async def test_call_service_set_switch(
    hass: HomeAssistant, mode, service
) -> None:
    """0 and 1 map to turn_off and turn_on; service names pass through."""
    calls = {
        name: async_mock_service(hass, "switch", name)
        for name in ("turn_on", "turn_off")
    }

    await call_service_async_set_switch(hass, "switch.grill_smoke", mode)
    await hass.async_block_till_done()

    assert len(calls[service]) == 1
    assert calls[service][0].data["entity_id"] == "switch.grill_smoke"
    other = "turn_on" if service == "turn_off" else "turn_off"
    assert not calls[other]


async def test_call_service_set_switch_unknown_mode(
    hass: HomeAssistant, caplog: pytest.LogCaptureFixture
) -> None:
    """An unknown mode is logged and calls no service."""
    calls = {
        name: async_mock_service(hass, "switch", name)
        for name in ("turn_on", "turn_off")
    }

    await call_service_async_set_switch(hass, "switch.grill_smoke", 5)
    await hass.async_block_till_done()

    assert "Unknown Mode" in caplog.text
    assert not calls["turn_on"]
    assert not calls["turn_off"]
