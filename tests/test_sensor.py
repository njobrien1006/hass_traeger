"""Tests for the sensor platform."""

import asyncio
import logging

import pytest
from aiointercept import aiointercept
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant, State
from homeassistant.helpers import entity_registry
from homeassistant.helpers.entity_registry import EntityRegistry
from pytest_homeassistant.common import MockConfigEntry
from syrupy.assertion import SnapshotAssertion

from custom_components.traeger.const import DOMAIN
from custom_components.traeger.sensor import SENSOR_ENTITIES

from .zzcommon import CallbackAPI, client_connect, client_disconnect, client_publish
from .zzMockResp import api_user_self, mqtt_msg

_LOGGER: logging.Logger = logging.getLogger(__package__)


@pytest.mark.usefixtures("socket_enabled")
async def test_sensor_platform(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    snapshot: SnapshotAssertion,
    http: aiointercept,
) -> None:
    """Test the sensor platform setup."""
    # pylint: disable=unused-argument

    registry = entity_registry.async_get(hass)

    # Map registry entries to a simplified dict for the snapshot
    entries = sorted(
        [
            {
                "entity_id": entry.entity_id,
                "unique_id": entry.unique_id,
                "translation_key": entry.translation_key,
                "device_class": entry.device_class,
                "original_name": entry.original_name,
            }
            for entry in registry.entities.values()
            if entry.config_entry_id == mock_config_entry.entry_id
            and entry.domain == "sensor"
        ],
        key=lambda entry: entry["entity_id"],
    )
    assert entries == snapshot


@pytest.mark.usefixtures("socket_enabled")
async def test_sensor_platform_asyncadd(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    snapshot: SnapshotAssertion,
    http: aiointercept,
) -> None:
    """Check async add for the post init additions"""

    traeger_client = hass.data[DOMAIN][mock_config_entry.entry_id]
    CallbackAPI(traeger_client, http)
    await client_connect(hass, traeger_client, api_user_self["resp"]["things"])

    await client_publish(hass, traeger_client, mqtt_msg)
    assert traeger_client.mqtt_client.grills_status.get("0123456789ab", {}) == mqtt_msg
    await client_disconnect(hass, traeger_client)
    registry = entity_registry.async_get(hass)

    # Map registry entries to a simplified dict for the snapshot
    entries = sorted(
        [
            {
                "entity_id": entry.entity_id,
                "unique_id": entry.unique_id,
                "translation_key": entry.translation_key,
                "device_class": entry.device_class,
                "original_name": entry.original_name,
            }
            for entry in registry.entities.values()
            if entry.config_entry_id == mock_config_entry.entry_id
            and entry.domain == "sensor"
        ],
        key=lambda entry: entry["entity_id"],
    )
    assert entries == snapshot


@pytest.mark.usefixtures("socket_enabled")
@pytest.mark.parametrize(
    "platform, entity_id, friendly_name",
    [
        ("sensor", "traeger_0123456789ab_ambient_temperature", "Ambient Temperature"),
        ("sensor", "traeger_0123456789ab_cook_id", "Cook ID"),
        ("sensor", "traeger_0123456789ab_cook_timer_end", "Cook Timer End"),
        ("sensor", "traeger_0123456789ab_cook_timer_start", "Cook Timer Start"),
        ("sensor", "traeger_0123456789ab_current_cycle", "Current Cycle"),
        ("sensor", "traeger_0123456789ab_current_step", "Current Step"),
        ("sensor", "traeger_0123456789ab_errors", "Errors"),
        ("sensor", "traeger_0123456789ab_pellet_level", "Pellet Level"),
        ("sensor", "traeger_0123456789ab_server_status", "Server Status"),
        ("sensor", "traeger_0123456789ab_sys_timer_end", "Sys Timer End"),
        ("sensor", "traeger_0123456789ab_sys_timer_start", "Sys Timer Start"),
        ("sensor", "traeger_0123456789ab_grill_time", "Grill Time"),
        ("sensor", "traeger_0123456789ab_auger_runtime", "Auger Runtime"),
        ("sensor", "traeger_0123456789ab_fan_runtime", "Fan Runtime"),
        ("sensor", "traeger_0123456789ab_cook_cycle", "Cook Cycle"),
        ("sensor", "traeger_0123456789ab_ignite_fail_count", "Ignite Fail Count"),
        ("sensor", "traeger_0123456789ab_overheat_count", "Overheat Count"),
        ("sensor", "traeger_0123456789ab_lowtemp_count", "Lowtemp Count"),
        ("sensor", "traeger_0123456789ab_state_index_count", "State Index Count"),
        ("sensor", "traeger_0123456789ab_wifi_rssi", "WifI RSSI"),
        ("sensor", "traeger_0123456789ab_wifi_ssid", "WifI SSID"),
    ],
)
async def test_sensor(
    platform,
    entity_id,
    friendly_name,
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    entity_registry: EntityRegistry,
    snapshot: SnapshotAssertion,
    http: aiointercept,
) -> None:
    """Test Sensor"""
    # pylint: disable=too-many-arguments,too-many-positional-arguments,redefined-outer-name

    mqtt_loca = SENSOR_ENTITIES[friendly_name]["json_loca"]
    if SENSOR_ENTITIES[friendly_name].get("enabledbydflt", True) is False:
        # Enable the entity
        entity_registry.async_update_entity(f"{platform}.{entity_id}", disabled_by=None)
        hass.config_entries.async_schedule_reload(mock_config_entry.entry_id)
        await hass.async_block_till_done()
    if (
        SENSOR_ENTITIES[friendly_name].get("entity_category", None)
        is EntityCategory.DIAGNOSTIC
    ):
        # Enable the entity
        entity_registry.async_update_entity(
            f"{platform}.{entity_id}", entity_category=None
        )
        hass.config_entries.async_schedule_reload(mock_config_entry.entry_id)
        await hass.async_block_till_done()

    traeger_client = hass.data[DOMAIN][mock_config_entry.entry_id]
    CallbackAPI(traeger_client, http)
    await client_connect(hass, traeger_client, api_user_self["resp"]["things"])

    # Get Entity Init Check
    entity = hass.states.get(f"{platform}.{entity_id}")
    # Check Entity
    assert isinstance(entity, State)
    assert entity.state == "unavailable"
    assert entity == snapshot(name="01-init")

    # Change Entity
    mqtt_msg_change = traeger_client.mqtt_client.grills_status["0123456789ab"]
    mqtt_msg_change["status"]["connected"] = True
    await client_publish(hass, traeger_client, mqtt_msg_change)

    # Get Entity Happy Check
    entity = hass.states.get(f"{platform}.{entity_id}")
    # Check Enttity
    assert isinstance(entity, State)
    assert entity.state != "unavailable"
    assert entity == snapshot(name="02-ready")

    # Change Entity
    mqtt_msg_change = traeger_client.mqtt_client.grills_status["0123456789ab"]
    mqtt_loca_splt = mqtt_loca.split(";")
    if len(mqtt_loca_splt) == 3:
        mqtt_msg_change[mqtt_loca_splt[0]][mqtt_loca_splt[1]][mqtt_loca_splt[2]] = 33
    if len(mqtt_loca_splt) == 2:
        mqtt_msg_change[mqtt_loca_splt[0]][mqtt_loca_splt[1]] = 22
    if len(mqtt_loca_splt) == 1:
        mqtt_msg_change[mqtt_loca_splt[0]] = 11
    await client_publish(hass, traeger_client, mqtt_msg_change)

    # Get Entity Trig Check
    entity = hass.states.get(f"{platform}.{entity_id}")
    # Check Enttity
    assert isinstance(entity, State)
    assert entity.state != "unavailable"
    assert entity == snapshot(name="03-changed")

    # Change Entity
    mqtt_msg_change = traeger_client.mqtt_client.grills_status["0123456789ab"]
    mqtt_msg_change["status"]["connected"] = False
    await client_publish(hass, traeger_client, mqtt_msg_change)

    # Get Entity Offline
    entity = hass.states.get(f"{platform}.{entity_id}")
    # Check Enttity
    assert isinstance(entity, State)
    assert entity.state == "unavailable"
    assert entity == snapshot(name="04-not_connected")

    await client_disconnect(hass, traeger_client)

@pytest.mark.usefixtures("socket_enabled")
async def test_traeger_cookcycle(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    snapshot: SnapshotAssertion,
    http: aiointercept,
) -> None:
    """Test Cook Cycles"""
    # pylint: disable=too-many-branches,too-many-statements

    traeger_client = hass.data[DOMAIN][mock_config_entry.entry_id]
    CallbackAPI(traeger_client, http)
    await client_connect(hass, traeger_client, api_user_self["resp"]["things"])

    # Get Entity Init Check
    entity = hass.states.get("sensor.traeger_0123456789ab_current_cycle")
    # Check Entity
    assert isinstance(entity, State)
    assert entity.state == "unavailable"
    assert entity == snapshot(name="01-init")

    # Put Grill in cook mode so we can expect the switch to be available.
    mqtt_msg_change = traeger_client.mqtt_client.grills_status["0123456789ab"]
    mqtt_msg_change["status"]["connected"] = True
    mqtt_msg_change["status"]["system_status"] = 6
    await client_publish(hass, traeger_client, mqtt_msg_change)

    # Get Entity Happy Check
    entity = hass.states.get("sensor.traeger_0123456789ab_current_cycle")
    # Check Enttity
    assert isinstance(entity, State)
    assert entity.state != "unavailable"
    assert entity == snapshot(name="02-ready")

    # Stop Test Cook Cycle
    await hass.services.async_call(
        "traeger",
        "set_traeger_cook",
        {
            "entity_id": "sensor.traeger_0123456789ab_current_cycle",
            "mode": "Stop Recipe",
        },
        blocking=True,
    )
    await hass.async_block_till_done()
    await asyncio.sleep(0.1)

    entity = hass.states.get("sensor.traeger_0123456789ab_current_cycle")
    # Check Enttity
    assert isinstance(entity, State)
    assert entity.state != "unavailable"
    assert entity == snapshot(name="03-stop")

    # Clear Test Cook Cycle
    await hass.services.async_call(
        "traeger",
        "set_traeger_cook",
        {
            "entity_id": "sensor.traeger_0123456789ab_current_cycle",
            "mode": "Clear Slot Recipe",
            "slot": 1,
        },
        blocking=True,
    )
    await hass.async_block_till_done()
    await asyncio.sleep(0.1)

    entity = hass.states.get("sensor.traeger_0123456789ab_current_cycle")
    # Check Enttity
    assert isinstance(entity, State)
    assert entity.state != "unavailable"
    assert entity == snapshot(name="04-clear")

    # Load Traeger Cook Cycle
    await hass.services.async_call(
        "traeger",
        "set_traeger_cook",
        {
            "entity_id": "sensor.traeger_0123456789ab_current_cycle",
            "mode": "Set Slot Recipe",
            "name": "CustomRecp",
            "steps": [
                {
                    "set_temp": 225,
                    "smoke": 1,
                    "keepwarm": 0,
                    "usetimer": 1,
                    "time_set": "08100",
                    "probe_set_temp": 0,
                },
                {
                    "set_temp": 375,
                    "smoke": 0,
                    "keepwarm": 0,
                    "usetimer": 0,
                    "time_set": "01800",
                    "probe_set_temp": 155,
                },
                {
                    "set_temp": 375,
                    "smoke": 0,
                    "keepwarm": 0,
                    "usetimer": 1,
                    "time_set": "00900",
                    "probe_set_temp": 0,
                },
            ],
            "slot": 1,
        },
        blocking=True,
    )
    await hass.async_block_till_done()
    await asyncio.sleep(0.1)

    entity = hass.states.get("sensor.traeger_0123456789ab_current_cycle")
    # Check Enttity
    assert isinstance(entity, State)
    assert entity.state != "unavailable"
    assert entity == snapshot(name="05-set")

    # Start Test Cook Cycle
    await hass.services.async_call(
        "traeger",
        "set_traeger_cook",
        {
            "entity_id": "sensor.traeger_0123456789ab_current_cycle",
            "mode": "Start Slot Recipe",
            "slot":1,
        },
        blocking=True,
    )
    await hass.async_block_till_done()
    await asyncio.sleep(0.1)

    entity = hass.states.get("sensor.traeger_0123456789ab_current_cycle")
    # Check Enttity
    assert isinstance(entity, State)
    assert entity.state != "unavailable"
    assert entity == snapshot(name="06-start")

    # Stop Test Cook Cycle
    await hass.services.async_call(
        "traeger",
        "set_traeger_cook",
        {
            "entity_id": "sensor.traeger_0123456789ab_current_cycle",
            "mode": "Stop Recipe",
        },
        blocking=True,
    )
    await hass.async_block_till_done()
    await asyncio.sleep(0.1)

    entity = hass.states.get("sensor.traeger_0123456789ab_current_cycle")
    # Check Enttity
    assert isinstance(entity, State)
    assert entity.state != "unavailable"
    assert entity == snapshot(name="07-stop")

    # Clear Test Cook Cycle
    await hass.services.async_call(
        "traeger",
        "set_traeger_cook",
        {
            "entity_id": "sensor.traeger_0123456789ab_current_cycle",
            "mode": "Clear Slot Recipe",
            "slot": 1,
        },
        blocking=True,
    )
    await hass.async_block_till_done()
    await asyncio.sleep(0.1)

    entity = hass.states.get("sensor.traeger_0123456789ab_current_cycle")
    # Check Enttity
    assert isinstance(entity, State)
    assert entity.state != "unavailable"
    assert entity == snapshot(name="08-clear")
