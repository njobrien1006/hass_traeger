"""Test the Traeger Client."""

import asyncio
import json
import logging
import socket
import threading
import time

import pytest
from aiointercept import aiointercept
from homeassistant.components.mqtt.async_client import AsyncMQTTClient
from homeassistant.core import HomeAssistant
from paho.mqtt.client import MQTTMessage, _WebsocketWrapper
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

class _PatchPaho:
    """Override Paho behavior"""
    # pylint: disable=protected-access,too-many-instance-attributes,too-few-public-methods
    def __init__(self, paho: AsyncMQTTClient):
        self.paho = paho
        self.blockmode = 0
        self.ratpts = 0
        self.presp = 0
        self.droppresp = False
        self.conackresp = 0
        self.dropconnack = False
        self.recon = 0
        self.droprecon = False
        self._patch_paho_socket()

    def setall(self, ibool):
        """Set all drop modes"""
        self.droppresp = ibool
        self.dropconnack = ibool
        self.droprecon = ibool

    def _patch_paho_socket(self) -> None:
        """Patch paho's socket creation and reconnect to simulate network drops."""
        sockthrd = threading.Event()
        self.paho.reconnect_delay_set(min_delay=1, max_delay=2)

        def _create_socket():
            """Paho's socket def override. Delete unused (only using WSS)"""
            sockthrd.set()
            _LOGGER.info("CreateSocket @ %s", time.time())
            sock = self.paho._create_socket_connection()
            sock = self.paho._ssl_wrap_socket(sock)
            sock.settimeout(self.paho._keepalive)

            wswrap = _WebsocketWrapper(
                socket=sock,
                host=self.paho._host,
                port=self.paho._port,
                is_ssl=self.paho._ssl,
                path=self.paho._websocket_path,
                extra_headers=self.paho._websocket_extra_headers,
            )

            recvsub = wswrap.recv
            recvthrd = threading.Event()

            def recv(*args, **kwargs) -> bytes:
                """WebsocketWrapper def override. On ping resp, send server disconnect instead."""
                recvthrd.set()
                rtrn = recvsub(*args, **kwargs)
                _LOGGER.info(
                    "recv payload: %s, ClientState: %s",
                    rtrn,
                    self.paho._state,
                )
                if rtrn == bytearray(b'\x00\x00\x06"\x00\n!\x00\x14'):  # Conack
                    self.conackresp += 1
                    if self.dropconnack:
                        _LOGGER.warning("rewrite conack")
                        return bytes(
                            bytearray(b"\x03\x00\x88\x00")
                        )  # Server Unavailable
                elif rtrn == bytearray(b"\xd0"):  # PRESP
                    self.presp += 1
                    if self.droppresp:
                        _LOGGER.warning("rewrite presp")
                        return bytes(bytearray(b"\xe0\x01\x8b"))  # Server Requested Disconnect
                return rtrn

            wswrap.recv = recv
            return wswrap

        self.paho._create_socket = _create_socket

        reconsub = self.paho.reconnect
        reconthrd = threading.Event()

        def _reconnect(*args, **kwargs):
            """Paho's reconnect def override. Raise OSError to get reconnect backoff loop."""
            reconthrd.set()
            _LOGGER.info("Reconnect def: %s", time.time())
            self.recon += 1
            if self.droprecon:
                raise OSError("Simulated network drop")
            return reconsub(*args, **kwargs)

        self.paho.reconnect = _reconnect

        consub = self.paho.connect_async
        conthrd = threading.Event()

        def connect_async(*args, **kwargs):
            """Paho's connect_async def override...Override keepalive."""
            conthrd.set()
            _LOGGER.info("Connect async def: %s", time.time())
            kwargs["keepalive"] = 1  # OVerride keepalive to 1 seconds for test
            return consub(*args, **kwargs)

        self.paho.connect_async = connect_async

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
async def test_reconnect_after_unexpected_drop(
    traeger_client: TraegerTestClient,
    http: aiointercept,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """confirm paho attempts to reconnect after a server disconnection"""

    # Get paho client
    paho = traeger_client.mqtt_client.mqtt_client

    ptch = _PatchPaho(paho)

    async with asyncio.timeout(15):
        await client_connect(
            traeger_client.hass, traeger_client, api_user_self["resp"]["things"]
        )
        assert _loop_thread_alive(traeger_client)
        _LOGGER.info("Connection Good....waiting for drop")
        while ptch.presp < 1:
            await asyncio.sleep(0.1)
        assert traeger_client.mqtt_client.state == 5
        ptch.setall(True)
        while ptch.recon <= 2:
            await asyncio.sleep(0.1)
        assert traeger_client.mqtt_client.state == 2
        ptch.setall(False)
        ptch.presp = 0
        while ptch.presp < 1:
            await asyncio.sleep(0.1)
        assert traeger_client.mqtt_client.state == 5

    assert any(
        "MQTT Reconnect attempt v1" in record.message
        for record in caplog.records
    )

    await traeger_client.kill()

    assert not _loop_thread_alive(traeger_client)
    assert not traeger_client.mqtt_client.loop_running
    assert traeger_client.mqtt_client.state == 0

@pytest.mark.usefixtures("socket_enabled")
async def test_connect_fail_behavior(
    http: aiointercept,
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """confirm paho attempts to reconnect after a server disconnection"""
    # pylint: disable=protected-access
    # Get paho client
    traeger_client = hass.data[DOMAIN][mock_config_entry.entry_id]
    paho = traeger_client.mqtt_client.mqtt_client
    ptch = _PatchPaho(paho)
    ptch.setall(True)

    traeger_client.mqtt_client.port = MQTTPORT
    traeger_client.mqtt_client.timeout = 1
    traeger_client.mqtt_client.maxconfail = 2
    traeger_client.api["timeout"] = 1
    await traeger_client.start(0)

    async with asyncio.timeout(15):
        # Wait for thread
        while not _loop_thread_alive(traeger_client):
            await asyncio.sleep(0.1)
        # Wait for recon
        while ptch.recon < 1:
            await asyncio.sleep(0.1)
        assert traeger_client.mqtt_client.state == 2
        while _loop_thread_alive(traeger_client):
            await asyncio.sleep(0.1)
        # Thread was stopped for MQTT Refresh
        assert any(
            "failed...Refresh URL" in record.message for record in caplog.records
        )

        # Wait for thread
        while not _loop_thread_alive(traeger_client):
            await asyncio.sleep(0.1)
        while _loop_thread_alive(traeger_client):
            await asyncio.sleep(0.1)
        # Thread was stopped passed off to next schdl mqtt refresh
        assert any(
            "failed...pass to next mqtt refresh" in record.message
            for record in caplog.records
        )
        assert not _loop_thread_alive(traeger_client)

        assert not traeger_client.get_cloudconnect("0123456789ab")

        # Move the scheduele up...
        traeger_client.api["mqtt_url_expires"] = time.time() + 30
        traeger_client._Traeger__reschedule(0)

        # Wait for thread
        while not _loop_thread_alive(traeger_client):
            await asyncio.sleep(0.1)
        while _loop_thread_alive(traeger_client):
            await asyncio.sleep(0.1)
        # Thread was killed as mqtt is not working
        assert any("failed...kill" in record.message for record in caplog.records)

        assert (
            traeger_client.mqtt_client.confail >= traeger_client.mqtt_client.maxconfail
        )

    assert not _loop_thread_alive(traeger_client)
    assert not traeger_client.mqtt_client.loop_running
    assert traeger_client.mqtt_client.state == 0


@pytest.mark.usefixtures("socket_enabled")
async def test_connect_fail_retry_behavior(
    http: aiointercept,
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """confirm paho attempts to reconnect after a server disconnection"""
    # Get paho client
    traeger_client = hass.data[DOMAIN][mock_config_entry.entry_id]
    paho = traeger_client.mqtt_client.mqtt_client
    ptch = _PatchPaho(paho)
    ptch.setall(True)

    traeger_client.mqtt_client.port = MQTTPORT
    traeger_client.mqtt_client.timeout = 1
    traeger_client.mqtt_client.maxconfail = 2
    traeger_client.api["timeout"] = 1
    await traeger_client.start(0)

    async with asyncio.timeout(15):
        # Wait for thread
        while not _loop_thread_alive(traeger_client):
            await asyncio.sleep(0.1)
        # Wait for recon
        while ptch.recon < 1:
            await asyncio.sleep(0.1)
        assert traeger_client.mqtt_client.state == 2
        while _loop_thread_alive(traeger_client):
            await asyncio.sleep(0.1)
        #Stage to connect
        ptch.setall(False)
        # Thread was stopped for MQTT Refresh
        assert any(
            "failed...Refresh URL" in record.message for record in caplog.records
        )

        # Wait for thread
        while not _loop_thread_alive(traeger_client):
            await asyncio.sleep(0.1)
        await asyncio.sleep(1)
        assert traeger_client.mqtt_client.state == 5
        assert traeger_client.mqtt_client.confail == 0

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
