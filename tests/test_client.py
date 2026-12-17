"""Test the Traeger Client."""

import asyncio
import copy
import json
import logging
import time

import pytest
from aiointercept import CallbackResult, aiointercept
from homeassistant.const import (
    ATTR_ENTITY_ID,
    EVENT_HOMEASSISTANT_STOP,
    SERVICE_TURN_OFF,
    SERVICE_TURN_ON,
)
from homeassistant.core import HomeAssistant
from pytest_homeassistant.common import MockConfigEntry
from syrupy.assertion import SnapshotAssertion

from custom_components.traeger.const import DOMAIN

from .conftest import MQTTPORT, TraegerTestClient
from .zzcommon import CallbackAPI, client_connect, client_disconnect, client_publish
from .zzMockResp import api_commands, api_mqtt, api_token, api_user_self, mqtt_msg

_LOGGER: logging.Logger = logging.getLogger(__package__)


# TestTraegerClient
async def test_handle_tokens(
    traeger_client: TraegerTestClient, http: aiointercept
) -> None:
    """test getting token"""
    http.clear()
    http.post(api_token["url"], payload=api_token["resp"])
    traeger_client.api["username"] = "JohnyTraeger@traeger.com"
    traeger_client.api["password"] = "abc123"
    response = await traeger_client.do_cognito()
    _LOGGER.warning("do cognito resp: %s", response)
    assert response.get("idToken", None) not in [None, ""]
    assert response.get("expiresIn", None) not in [None, ""]


async def test_handle_tokens_bad_user_pass(
    traeger_client: TraegerTestClient, http: aiointercept
) -> None:
    """test getting token with bad PAR"""
    http.clear()
    http.post(api_token["url"], payload={"error": "badpass"})
    traeger_client.api["username"] = ""
    traeger_client.api["password"] = ""
    response = await traeger_client.do_cognito()
    _LOGGER.warning("do cognito resp: %s", response)
    assert response == {"error": "badpass"}


async def test_handle_bad_api_status(
    traeger_client: TraegerTestClient,
    http: aiointercept,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """test getting token"""
    http.clear()
    http.post(api_token["url"], payload=api_token["resp"], status=404)
    traeger_client.api["username"] = "JohnyTraeger@traeger.com"
    traeger_client.api["password"] = "abc123"
    response = await traeger_client.do_cognito()
    _LOGGER.warning("do cognito resp: %s", response)
    assert any(
        f"Command to {api_token['url']} returned HTTP 404" in record.message
        for record in caplog.records
    )


async def test_handle_user(
    traeger_client: TraegerTestClient, http: aiointercept
) -> None:
    """test getting user data"""
    http.clear()
    http.post(api_token["url"], payload=api_token["resp"])
    http.get(api_user_self["url"], payload=api_user_self["resp"])
    traeger_client.api["username"] = "JohnyTraeger@traeger.com"
    traeger_client.api["password"] = "abc123"
    response = await traeger_client.get_user_data()
    _LOGGER.warning("do cognito resp: %s", response)
    assert response.get("username", None) not in [None, ""]
    assert response.get("things", None) not in [None, ""]


async def test_handle_user_bad(
    traeger_client: TraegerTestClient, http: aiointercept
) -> None:
    """test getting user data with bad data"""
    http.clear()
    http.post(api_token["url"], payload={"error": "badpass"})
    http.get(api_user_self["url"], payload={"error": "badtoken"})
    traeger_client.api["username"] = ""
    traeger_client.api["password"] = ""
    response = await traeger_client.get_user_data()
    _LOGGER.warning("do cognito resp: %s", response)
    assert response == {"error": "badtoken"}


async def test_handle_user_tokenrefresh(
    traeger_client: TraegerTestClient, http: aiointercept
) -> None:
    """test getting user data via refresh token"""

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

    http.clear()
    http.post(api_token["url"], callback=ha_token_callback, repeat=True)
    http.post(f"{api_token['url']}/refresh", callback=ha_token_callback, repeat=True)
    http.get(api_user_self["url"], payload=api_user_self["resp"], repeat=True)
    traeger_client.api["username"] = "JohnyTraeger@traeger.com"
    traeger_client.api["password"] = "abc123"
    response = await traeger_client.get_user_data()
    _LOGGER.warning("get user data resp: %s\n%s", response, traeger_client.api)

    traeger_client.api["api_expires"] = time.time() + 30

    response = await traeger_client.get_user_data()
    _LOGGER.warning("get user data resp: %s\n%s", response, traeger_client.api)
    assert response.get("username", None) not in [None, ""]
    assert response.get("things", None) not in [None, ""]


async def test_handle_user_tokenrefresh_fail(
    traeger_client: TraegerTestClient,
    http: aiointercept,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """test getting user data via refresh token (fail) and retry (user/pass)"""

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
            #Removing idToken causes an error
            resp.pop("idToken", None)
        return CallbackResult(status=200, payload=resp)

    http.clear()
    http.post(api_token["url"], callback=ha_token_callback, repeat=True)
    http.post(f"{api_token['url']}/refresh", callback=ha_token_callback, repeat=True)
    http.get(api_user_self["url"], payload=api_user_self["resp"], repeat=True)
    traeger_client.api["username"] = "JohnyTraeger@traeger.com"
    traeger_client.api["password"] = "abc123"
    traeger_client.api["timeout"] = 0.1
    response = await traeger_client.get_user_data()
    _LOGGER.warning("get user data resp: %s\n%s", response, traeger_client.api)

    traeger_client.api["api_expires"] = time.time() + 30

    response = await traeger_client.get_user_data()
    _LOGGER.warning("get user data resp: %s\n%s", response, traeger_client.api)
    assert response
    assert any(
        "We had an exception: 'idToken'" in record.message for record in caplog.records
    )


async def test_handle_getgrills(
    traeger_client: TraegerTestClient, http: aiointercept
) -> None:
    """test getting grills from user data"""
    http.clear()
    http.post(api_token["url"], payload=api_token["resp"])
    http.get(api_user_self["url"], payload=api_user_self["resp"])
    traeger_client.api["username"] = "JohnyTraeger@traeger.com"
    traeger_client.api["password"] = "abc123"
    await traeger_client.update_grills()
    assert traeger_client.grills
    _LOGGER.error("do cognito resp: %s", traeger_client.grills)


async def test_handle_getgrills_bad(
    traeger_client: TraegerTestClient, http: aiointercept
) -> None:
    """test getting grills from user data...bad data"""
    http.clear()
    http.post(api_token["url"], payload=api_token["resp"])
    http.get(api_user_self["url"], payload={"error": "baduserdata"})
    traeger_client.api["username"] = "JohnyTraeger@traeger.com"
    traeger_client.api["password"] = "abc123"
    await traeger_client.update_grills()
    assert not traeger_client.grills
    _LOGGER.error("do cognito resp: %s", traeger_client.grills)


async def test_handle_getgrills_bad_notjson(
    traeger_client: TraegerTestClient, http: aiointercept
) -> None:
    """test getting grills from user data...bad data"""
    http.clear()
    http.post(api_token["url"], payload=api_token["resp"])
    http.get(api_user_self["url"], payload="badjson")
    traeger_client.api["username"] = "JohnyTraeger@traeger.com"
    traeger_client.api["password"] = "abc123"
    await traeger_client.update_grills()
    assert not traeger_client.grills
    _LOGGER.error("do cognito resp: %s", traeger_client.grills)


async def test_handle_api_timeout(
    traeger_client: TraegerTestClient,
    http: aiointercept,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """test getting grills from user data"""
    # pylint: disable=unused-argument

    def callback(url, **kwargs):
        """Setup API Callbacks"""
        time.sleep(2)
        return CallbackResult(status=200, payload="dontmatter..TO")

    http.clear()
    http.post(api_token["url"], callback=callback)
    http.get(api_user_self["url"], payload=api_user_self["resp"])
    traeger_client.api["timeout"] = 1
    traeger_client.api["username"] = "JohnyTraeger@traeger.com"
    traeger_client.api["password"] = "abc123"
    await traeger_client.update_grills()
    assert any(
        f"Timeout error fetching information from {api_token['url']}" in record.message
        for record in caplog.records
    )
    _LOGGER.error("do cognito resp: %s", traeger_client.grills)


async def test_handle_mqtturl(
    traeger_client: TraegerTestClient, http: aiointercept
) -> None:
    """test getting mqtt url"""
    http.clear()
    http.post(api_token["url"], payload=api_token["resp"])
    http.post(api_mqtt["url"], payload=api_mqtt["resp"])
    traeger_client.api["username"] = "JohnyTraeger@traeger.com"
    traeger_client.api["password"] = "abc123"
    response = await traeger_client.refresh_mqtt_url()
    _LOGGER.warning("do cognito resp: %s", response)
    assert traeger_client.api["mqtt_url_expires"] not in [None, "", 0]
    assert traeger_client.api["mqtt_url"] not in [None, "", 0]


async def test_handle_mqtturl_bad(
    traeger_client: TraegerTestClient,
    http: aiointercept,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """test getting mqtt url bad"""
    http.clear()
    http.post(api_token["url"], payload={"error": "badpass"})
    http.post(api_mqtt["url"], payload={"error": "badtoken"})
    traeger_client.api["username"] = ""
    traeger_client.api["password"] = ""
    response = await traeger_client.refresh_mqtt_url()
    assert any(
        "We had an exception: 'expiresIn'" in record.message
        for record in caplog.records
    )
    _LOGGER.warning("do cognito resp: %s", response)


async def test_handle_mqtturl_badjson(
    traeger_client: TraegerTestClient,
    http: aiointercept,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """test getting mqtt url with non number resposne"""
    # pylint: disable=unused-argument
    def callback(url, **kwargs):
        """Setup API Callbacks"""
        resp = copy.deepcopy(api_mqtt["resp"])
        resp["expirationSeconds"] = f"string={resp["expirationSeconds"]}"
        return CallbackResult(status=200, payload=resp)

    http.clear()
    http.post(api_token["url"], payload=api_token["resp"])
    http.post(api_mqtt["url"], callback=callback)
    traeger_client.api["username"] = "JohnyTraeger@traeger.com"
    traeger_client.api["password"] = "abc123"
    response = await traeger_client.refresh_mqtt_url()
    assert any(
        "Other Error Failed to Parse MQTT URL" in record.message
        for record in caplog.records
    )
    _LOGGER.warning("do cognito resp: %s", response)


async def test_handle_cmd(
    traeger_client: TraegerTestClient, http: aiointercept
) -> None:
    """test grill command"""
    http.clear()
    http.post(api_token["url"], payload=api_token["resp"])
    http.post(api_commands["url"], payload=api_commands["resp"])
    traeger_client.api["username"] = "JohnyTraeger@traeger.com"
    traeger_client.api["password"] = "abc123"
    await traeger_client.reset_timer("0123456789ab")
    assert http.last_request.kwargs.get("json", {}) == {"command": "13"}


async def test_handle_cmd_bad(
    traeger_client: TraegerTestClient,
    http: aiointercept,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """test grill command"""
    http.clear()
    http.post(api_token["url"], payload={"error": "badpass"})
    http.post(api_commands["url"], payload={"error": "badtoken"})
    traeger_client.api["username"] = "JohnyTraeger@traeger.com"
    traeger_client.api["password"] = None
    await traeger_client.reset_timer("0123456789ab")
    assert any(
        "We had an exception: 'expiresIn'" in record.message
        for record in caplog.records
    )


@pytest.mark.usefixtures("socket_enabled")
async def test_client_missing_sts(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    snapshot: SnapshotAssertion,
    http: aiointercept,
) -> None:
    """Test Bad MQTT formation"""
    # pylint: disable=unused-argument

    traeger_client = hass.data[DOMAIN][mock_config_entry.entry_id]
    CallbackAPI(traeger_client, http)
    await client_connect(hass, traeger_client, api_user_self["resp"]["things"])

    # Set Connected
    mqtt_msg_change = traeger_client.mqtt_client.grills_status["0123456789ab"]
    mqtt_msg_change["status"]["connected"] = True
    await client_publish(hass, traeger_client, mqtt_msg_change)
    grill_msg = traeger_client.mqtt_client.grills_status.get("0123456789ab", {})
    assert grill_msg["status"]

    # Set Null Status
    mqtt_msg_change = copy.deepcopy(mqtt_msg)
    mqtt_msg_change.pop("status", None)
    await client_publish(hass, traeger_client, mqtt_msg_change)
    grill_msg = traeger_client.mqtt_client.grills_status.get("0123456789ab", {})
    _LOGGER.warning("Bad Grill MSG: %s", grill_msg)
    assert not grill_msg.get("status", False)

    # Set UnConnected
    mqtt_msg_change = copy.deepcopy(mqtt_msg)
    mqtt_msg_change["status"]["connected"] = False
    await client_publish(hass, traeger_client, mqtt_msg_change)
    grill_msg = traeger_client.mqtt_client.grills_status.get("0123456789ab", {})
    assert grill_msg["status"]

    await client_disconnect(hass, traeger_client)


@pytest.mark.usefixtures("socket_enabled")
async def test_connect_cmds(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    snapshot: SnapshotAssertion,
    http: aiointercept,
) -> None:
    """test switch connect cmds"""

    traeger_client = hass.data[DOMAIN][mock_config_entry.entry_id]
    CallbackAPI(traeger_client, http)
    # traeger_client.mqtt_client.ssl = False
    traeger_client.mqtt_client.port = MQTTPORT

    mode_1 = SERVICE_TURN_ON
    mode_0 = SERVICE_TURN_OFF
    for item in [
        {"mode": mode_1, "con": True, "state": "on", "Sname": "01-On"},
        {"mode": mode_0, "con": False, "state": "off", "Sname": "02-Off"},
        {"mode": mode_1, "con": True, "state": "on", "Sname": "03-On"},
        {"mode": mode_0, "con": False, "state": "off", "Sname": "04-Off"},
        {"mode": mode_1, "con": True, "state": "on", "Sname": "05-On", "mqtexp": True},
        {"mode": mode_0, "con": False, "state": "off", "Sname": "06-Off"},
        {"mode": mode_1, "con": True, "state": "on", "Sname": "07-On"},
        {"mode": mode_0, "con": False, "state": "off", "Sname": "08-Off"},
        {
            "mode": mode_1,
            "con": True,
            "state": "on",
            "Sname": "09-On",
            "apiexp": True,
            "mqtexp": True,
        },
        {"mode": mode_0, "con": False, "state": "off", "Sname": "10-Off"},
    ]:
        _LOGGER.warning("tcmds: %s", item)
        if item.get("apiexp", False):
            traeger_client.api["api_expires"] = time.time() + 30
        if item.get("mqtexp", False):
            traeger_client.api["mqtt_url_expires"] = time.time() + 30


        await hass.services.async_call(
            "switch",
            item["mode"],
            {ATTR_ENTITY_ID: "switch.traeger_0123456789ab_connect"},
            blocking=True,
        )
        await hass.async_block_till_done()
        while item["con"] != (traeger_client.mqtt_client.state == 5):
            await asyncio.sleep(0.05)
        await client_publish(hass, traeger_client, mqtt_msg)

        # Get Entity Trig Check
        entity = hass.states.get("switch.traeger_0123456789ab_connect")
        # Check Enttity
        assert (traeger_client.mqtt_client.state == 5) == item["con"]
        assert entity.state == item["state"]
        if item["Sname"] == "01-On":
            assert entity == snapshot(name=item["Sname"])
        assert {
            "apicalls": traeger_client.apicalls,
            "mqttmsgs": traeger_client.mqtt_client.msgcount,
        } == snapshot(name=f"{item['Sname']}remotecalls")

        if item["con"]:
            # Try Running another start to see if it handles the task already running.
            await traeger_client.start(0)


@pytest.mark.usefixtures("socket_enabled")
async def test_connect_autoupdate(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    snapshot: SnapshotAssertion,
    http: aiointercept,
) -> None:
    """test mqtt token auto refresh"""
    # pylint: disable=unused-argument,unused-variable

    api_mqtt_resp = copy.deepcopy(api_mqtt["resp"])
    api_mqtt_resp["expirationSeconds"] = 1
    # Register Callbacks
    http.clear()
    http.post(api_token["url"], payload=api_token["resp"], repeat=True)
    http.get(api_user_self["url"], payload=api_user_self["resp"], repeat=True)
    http.post(api_mqtt["url"], payload=api_mqtt_resp, repeat=True)
    traeger_client = hass.data[DOMAIN][mock_config_entry.entry_id]
    CallbackAPI(traeger_client, http)
    # traeger_client.mqtt_client.ssl = False
    traeger_client.mqtt_client.port = MQTTPORT

    traeger_client.min_dly = 1
    await traeger_client.main()
    await asyncio.sleep(0.8)

    # Check CONN Update Multiple Times
    for x in range(1, 2):
        # Check CON
        assert traeger_client.mqtt_client.state

        mem_mqtt_url_expires = traeger_client.api["mqtt_url_expires"]
        assert traeger_client.api["mqtt_url_expires"] - time.time() < 10

        await asyncio.sleep(1.0)

        assert traeger_client.api["mqtt_url_expires"] != mem_mqtt_url_expires

    await traeger_client.kill()
    await asyncio.sleep(0.2)

    # Check CON
    assert not traeger_client.mqtt_client.state


@pytest.mark.usefixtures("socket_enabled")
async def test_connect_reconnectbadmqtt(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    http: aiointercept,
) -> None:
    """test api_mqtt with bad response and backoff"""
    # pylint: disable=unused-argument

    api_mqtt_resp = copy.deepcopy(api_mqtt["resp"])
    api_mqtt_resp["expirationSeconds"] = 1
    # Register Callbacks
    http.clear()
    http.post(api_token["url"], payload=api_token["resp"], repeat=True)
    http.get(api_user_self["url"], payload=api_user_self["resp"], repeat=True)
    http.post(api_mqtt["url"], payload=api_mqtt_resp, repeat=True)
    traeger_client = hass.data[DOMAIN][mock_config_entry.entry_id]
    CallbackAPI(traeger_client, http)
    # traeger_client.mqtt_client.ssl = False
    traeger_client.mqtt_client.port = MQTTPORT

    traeger_client.min_dly = 1
    await traeger_client.main()
    await asyncio.sleep(0.8)

    assert traeger_client.mqtt_client.state

    mem_mqtt_url_expires = traeger_client.api["mqtt_url_expires"]
    assert traeger_client.api["mqtt_url_expires"] - time.time() < 10

    await asyncio.sleep(1.0)

    assert traeger_client.api["mqtt_url_expires"] != mem_mqtt_url_expires

    http.post(api_mqtt["url"], payload={}, repeat=True)

    await asyncio.sleep(3)

    assert traeger_client.api["mqtt_url_expires"] < time.time()

    http.post(api_mqtt["url"], payload=api_mqtt_resp, repeat=True)

    # The retry delay has backed off by now, so wait for the next retry to
    # get a new URL instead of checking after a fixed time.
    async with asyncio.timeout(10):
        while traeger_client.api["mqtt_url_expires"] <= time.time():
            await asyncio.sleep(0.05)

    await traeger_client.kill()
    await asyncio.sleep(0.2)

    # Check CON
    assert not traeger_client.mqtt_client.state


@pytest.mark.usefixtures("socket_enabled")
async def test_connect_regen(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    http: aiointercept,
) -> None:
    """test task kill with main in progress"""
    # pylint: disable=unused-argument,protected-access

    api_mqtt_resp = copy.deepcopy(api_mqtt["resp"])
    api_mqtt_resp["expirationSeconds"] = 1
    # Register Callbacks
    http.clear()
    http.post(api_token["url"], payload=api_token["resp"], repeat=True)
    http.get(api_user_self["url"], payload=api_user_self["resp"], repeat=True)

    def stdcallback(url, **kwargs):
        """Setup API Callbacks"""
        return CallbackResult(status=200, payload=api_mqtt_resp)

    def dlycallback(url, **kwargs):
        """Setup API Callbacks"""
        time.sleep(2)
        return CallbackResult(status=200, payload=api_mqtt_resp)

    http.post(api_mqtt["url"], callback=stdcallback, repeat=True)
    traeger_client = hass.data[DOMAIN][mock_config_entry.entry_id]
    CallbackAPI(traeger_client, http)
    # traeger_client.mqtt_client.ssl = False
    traeger_client.mqtt_client.port = MQTTPORT

    traeger_client.min_dly = 1
    await traeger_client.main()
    await asyncio.sleep(0.8)

    assert traeger_client.mqtt_client.state

    mem_mqtt_url_expires = traeger_client.api["mqtt_url_expires"]
    assert traeger_client.api["mqtt_url_expires"] - time.time() < 10

    await asyncio.sleep(1.0)

    assert traeger_client.api["mqtt_url_expires"] != mem_mqtt_url_expires

    http.post(api_mqtt["url"], callback=dlycallback, repeat=True)

    await asyncio.sleep(1.0)

    generation = traeger_client._generation
    await traeger_client.kill()
    assert traeger_client._generation != generation

    await asyncio.sleep(1.0)

    assert traeger_client.loop_task is None

    # Check CON
    assert not traeger_client.mqtt_client.state

@pytest.mark.usefixtures("socket_enabled")
async def test_ha_shutdown(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    http: aiointercept,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """test switch connect cmds"""

    traeger_client = hass.data[DOMAIN][mock_config_entry.entry_id]
    CallbackAPI(traeger_client, http)
    # traeger_client.mqtt_client.ssl = False
    traeger_client.mqtt_client.port = MQTTPORT

    await client_connect(hass, traeger_client, api_user_self["resp"]["things"])

    assert traeger_client.mqtt_client.state
    hass.bus.async_fire(EVENT_HOMEASSISTANT_STOP)
    await asyncio.sleep(0.2)
    assert not traeger_client.mqtt_client.state

    assert any(
        "Traeger 'async_shutdown'" in record.message
        for record in caplog.records
    )

    assert traeger_client.loop_task is None


@pytest.mark.usefixtures("socket_enabled")
async def test_one_callback_per_entity(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    http: aiointercept,
) -> None:
    """Each entity registers one grill callback, so each update writes its state once."""
    traeger_client = hass.data[DOMAIN][mock_config_entry.entry_id]
    CallbackAPI(traeger_client, http)
    # The first grill message adds the probe (accessory) entities.
    await client_connect(hass, traeger_client, api_user_self["resp"]["things"])

    callbacks = traeger_client.grill_callbacks["0123456789ab"]
    owners = [callback.__self__ for callback in callbacks]
    accessory_owners = [owner for owner in owners if hasattr(owner, "sensor_id")]
    assert accessory_owners, "expected probe entities to be added"
    duplicated = sorted(
        {type(owner).__name__ for owner in owners if owners.count(owner) > 1}
    )
    assert duplicated == []

    await client_disconnect(hass, traeger_client)
