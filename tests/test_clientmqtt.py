"""Test the Traeger Client."""

import asyncio
import json
import logging
import socket
import threading
import time

import pytest
from aiointercept import aiointercept
from homeassistant.core import HomeAssistant
from paho.mqtt.client import MQTTMessage
from pytest_homeassistant.common import MockConfigEntry

from custom_components.traeger.const import DOMAIN

from .conftest import MQTTPORT, TraegerTestClient
from .zzcommon import client_connect, client_disconnect
from .zzMockResp import api_user_self, mqtt_msg

_LOGGER: logging.Logger = logging.getLogger(__package__)
"""Test Traeger MQTT"""


# pylint: disable=unused-argument
@pytest.mark.usefixtures("socket_enabled")
async def test_connect_pub(
    traeger_client: TraegerTestClient, http: aiointercept
) -> None:
    """Test connect and publish"""
    await client_connect(
        traeger_client.hass, traeger_client, api_user_self["resp"]["things"]
    )
    traeger_client.mqtt_client.mqtt_client.publish(
        "prod/thing/update/0123456789ab", b"{}", qos=1
    )
    await asyncio.sleep(0.05)
    assert traeger_client.mqtt_client.grills_status["0123456789ab"] == {}
    await client_disconnect(traeger_client.hass, traeger_client)


@pytest.mark.usefixtures("socket_enabled")
async def test_connect_pub_unsubscribe(
    traeger_client: TraegerTestClient, http: aiointercept
) -> None:
    """Test connect and publish"""
    await client_connect(
        traeger_client.hass, traeger_client, api_user_self["resp"]["things"]
    )
    traeger_client.mqtt_client.mqtt_client.publish(
        "prod/thing/update/0123456789ab", b"{}", qos=1
    )
    await asyncio.sleep(0.05)
    # traeger_client.mqtt_client.mqtt_client.unsubscribe("prod/thing/update/0123456789ab")
    await client_disconnect(traeger_client.hass, traeger_client)


@pytest.mark.usefixtures("socket_enabled")
async def test_connect_bad_pub(
    traeger_client: TraegerTestClient, http: aiointercept
) -> None:
    """Test connect and bad publish"""
    await client_connect(
        traeger_client.hass, traeger_client, api_user_self["resp"]["things"]
    )
    traeger_client.mqtt_client.mqtt_client.publish(
        "prod/thing/update/0123456789ab", b"{}", qos=1
    )
    traeger_client.mqtt_client.mqtt_client.publish(
        "prod/thing/update/0123456789ab", b"{badjson}", qos=1
    )
    await asyncio.sleep(0.05)
    assert traeger_client.mqtt_client.grills_status.get("0123456789ab", {}) == {}
    await client_disconnect(traeger_client.hass, traeger_client)


@pytest.mark.usefixtures("socket_enabled")
async def test_connect_grillmsg(
    traeger_client: TraegerTestClient, http: aiointercept
) -> None:
    """Test connect and send grill mqtt msg"""
    await client_connect(
        traeger_client.hass, traeger_client, api_user_self["resp"]["things"]
    )
    traeger_client.mqtt_client.mqtt_client.publish(
        "prod/thing/update/0123456789ab", json.dumps(mqtt_msg).encode("utf-8"), qos=1
    )
    await asyncio.sleep(0.05)
    assert traeger_client.mqtt_client.grills_status.get("0123456789ab", {}) == mqtt_msg
    await client_disconnect(traeger_client.hass, traeger_client)


def test_handle_bad_topic(traeger_client: TraegerTestClient) -> None:
    """test handling MQTT messages."""
    message = MQTTMessage(topic=b"prod/thing/updb")
    message.payload = b"InvalidJSON"
    # Don't throw on this:
    traeger_client.mqtt_client.mqtt_onmessage(traeger_client.mqtt_client, None, message)
    assert traeger_client.mqtt_client.grills_status == {}


def test_handle_bad_message(traeger_client: TraegerTestClient) -> None:
    """test handling MQTT messages."""
    message = MQTTMessage(topic=b"prod/thing/update/0123456789ab")
    message.payload = b"InvalidJSON"
    # Don't throw on this:
    traeger_client.mqtt_client.mqtt_onmessage(traeger_client.mqtt_client, None, message)
    assert traeger_client.mqtt_client.grills_status == {}


def test_handle_good_topic_and_message(traeger_client: TraegerTestClient) -> None:
    """test handling MQTT messages."""
    message = MQTTMessage(topic=b"prod/thing/update/0123456789ab")
    message.payload = b'{"thingerName":"Johnys Grill"}'
    # Don't throw on this:
    traeger_client.mqtt_client.mqtt_onmessage(traeger_client.mqtt_client, None, message)
    assert traeger_client.mqtt_client.grills_status["0123456789ab"] == json.loads(
        message.payload
    )


def _drop_connection(traeger_client: TraegerTestClient) -> None:
    """Close the MQTT socket under paho, as a network drop would."""
    # pylint: disable=protected-access
    websocket = traeger_client.mqtt_client.mqtt_client.socket()
    websocket._socket.shutdown(socket.SHUT_RDWR)


def _loop_thread_alive(traeger_client: TraegerTestClient) -> bool:
    """Tell whether paho's network loop thread is running."""
    # pylint: disable=protected-access
    thread = traeger_client.mqtt_client.mqtt_client._thread
    return thread is not None and thread.is_alive()


@pytest.mark.usefixtures("socket_enabled")
async def test_kill_after_unexpected_drop(
    traeger_client: TraegerTestClient, http: aiointercept
) -> None:
    """kill() stops paho's loop after an unexpected drop."""
    await client_connect(
        traeger_client.hass, traeger_client, api_user_self["resp"]["things"]
    )
    assert _loop_thread_alive(traeger_client)

    _drop_connection(traeger_client)
    async with asyncio.timeout(5):
        while traeger_client.mqtt_client.state != 0:
            await asyncio.sleep(0.05)
    # paho is now waiting to reconnect, and its thread is still running.
    assert _loop_thread_alive(traeger_client)

    await traeger_client.kill()

    assert not _loop_thread_alive(traeger_client)
    assert not traeger_client.mqtt_client.loop_running
    assert traeger_client.mqtt_client.state == 0


@pytest.mark.usefixtures("socket_enabled")
async def test_disconnect_when_never_connected(
    traeger_client: TraegerTestClient,
) -> None:
    """disconnect() is safe when no loop was started."""
    assert not traeger_client.mqtt_client.loop_running
    await traeger_client.mqtt_client.disconnect()
    assert traeger_client.mqtt_client.state == 0
    assert not traeger_client.mqtt_client.loop_running


@pytest.mark.usefixtures("socket_enabled")
async def test_kill_during_reconnect(
    traeger_client: TraegerTestClient, http: aiointercept
) -> None:
    """kill() during main()'s URL-refresh reconnect leaves no connection behind."""
    traeger_client.grills = api_user_self["resp"]["things"]
    await client_connect(
        traeger_client.hass, traeger_client, api_user_self["resp"]["things"]
    )

    # Slow down the disconnect so kill() lands in the middle of it.
    paho = traeger_client.mqtt_client.mqtt_client
    loop_stop = paho.loop_stop
    stopping = threading.Event()

    def slow_loop_stop():
        stopping.set()
        time.sleep(0.5)
        return loop_stop()

    paho.loop_stop = slow_loop_stop

    # An expired URL makes main() get a new one, disconnect, then reconnect.
    traeger_client.api["mqtt_url_expires"] = time.time()
    main = asyncio.create_task(traeger_client.main())
    async with asyncio.timeout(5):
        while not stopping.is_set():
            await asyncio.sleep(0.01)

    await traeger_client.kill()
    await main
    await asyncio.sleep(0.5)  # Time for a reconnect, if one was started.

    assert not _loop_thread_alive(traeger_client)
    assert traeger_client.mqtt_client.state == 0


async def _connect_entry_client(hass: HomeAssistant, entry: MockConfigEntry):
    """Connect the config entry's client to the test broker; return the client."""
    # pylint: disable=protected-access
    traeger_client = hass.data[DOMAIN][entry.entry_id]
    traeger_client.mqtt_client.port = MQTTPORT
    traeger_client.api["mqtt_url"] = "wss://127.0.0.1/mqtt?1391charsWORTHofCreds"
    await traeger_client._Traeger__get_mqtt_client()
    return traeger_client


@pytest.mark.usefixtures("socket_enabled")
async def test_assigned_clientid_saved(
    hass: HomeAssistant, mock_config_entry: MockConfigEntry
) -> None:
    """With no saved client id, the server assigns one and it is saved in the entry."""
    assert not mock_config_entry.data.get("mqtt_clientid")

    traeger_client = await _connect_entry_client(hass, mock_config_entry)

    assigned = traeger_client.mqtt_client.clientid
    assert assigned
    assert mock_config_entry.data["mqtt_clientid"] == assigned


@pytest.mark.usefixtures("socket_enabled")
async def test_assigned_clientid_reused_on_reconnect(
    hass: HomeAssistant, mock_config_entry: MockConfigEntry
) -> None:
    """A reconnect in the same session keeps the assigned client id."""
    traeger_client = await _connect_entry_client(hass, mock_config_entry)
    assigned = traeger_client.mqtt_client.clientid

    # As main() does when it refreshes the MQTT URL.
    await traeger_client.mqtt_client.disconnect()
    await _connect_entry_client(hass, mock_config_entry)

    assert traeger_client.mqtt_client.clientid == assigned
    assert mock_config_entry.data["mqtt_clientid"] == assigned
    # Kept in step with the entry, so a reconnect does not log and save it again.
    assert traeger_client.api["mqtt_clientid"] == assigned
