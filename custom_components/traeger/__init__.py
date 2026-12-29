"""
Custom integration to integrate traeger with Home Assistant.

For more details about this integration, please refer to
https://github.com/njobrien1006/hass_traeger
"""
import logging
import time
from pathlib import Path
from typing import Any

import probatio
import voluptuous as vol
from homeassistant.components import websocket_api
from homeassistant.components.number import DOMAIN as NUMBER_DOMAIN
from homeassistant.components.sensor import DOMAIN as SENSOR_DOMAIN
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EVENT_HOMEASSISTANT_STOP
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import service
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.typing import ConfigType

from .const import (
    DOMAIN,
    PLATFORMS,
    STARTUP_MESSAGE,
)
from .traeger import Traeger
from .utils import init_resource, register_static_path

_LOGGER: logging.Logger = logging.getLogger(__package__)

# Define CONFIG_SCHEMA as config entry only
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

@websocket_api.websocket_command(
    {
        probatio.Required("type"): f"{DOMAIN}/send_command",
        probatio.Required("grill"): str,
        probatio.Required("cmd"): str,
    }
)
@callback
def ws_send_command(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Return the status of a device."""
    for entry in hass.data[DOMAIN]:
        grills = hass.data[DOMAIN][entry].api.get("grills",[])
        if msg["grill"] in grills:
            connection.send_result(
                msg["id"],
                {
                    "status": "ok",
                    "time": time.time(),
                    "grill": msg["grill"],
                    "cmd": msg["cmd"],
                    "resp": hass.data[DOMAIN][entry].sync__send_command(
                        msg["grill"], msg["cmd"]
                    ),

                },
            )
            return
    connection.send_error(msg["id"], "not_found", f"{msg["grill"]} not found")
    return

async def async_setup(hass: HomeAssistant, config: ConfigType):  # pylint: disable=unused-argument
    """
    Set up this integration using YAML is not supported.
    Setup Service platform.
    """
    service.async_register_platform_entity_service(
        hass,
        DOMAIN,
        "set_custom_cook",
        entity_domain=NUMBER_DOMAIN,
        schema={vol.Required("steps", default=dict): list},
        func="set_custom_cook",
    )
    service.async_register_platform_entity_service(
        hass,
        DOMAIN,
        "set_traeger_cook",
        entity_domain=SENSOR_DOMAIN,
        schema={
            vol.Optional("mode", default="steps"): cv.string,
            vol.Optional("steps"): list,
            vol.Optional("name"): cv.string,
            vol.Optional("slot"): cv.positive_int,
        },
        func="set_traeger_cook",
    )
    websocket_api.async_register_command(hass, ws_send_command)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry):
    """Set up this integration using UI."""
    if hass.data.get(DOMAIN) is None:
        hass.data.setdefault(DOMAIN, {})
        _LOGGER.info(STARTUP_MESSAGE)

    #www lovelace resource registation
    version = getattr(hass.data["integrations"][DOMAIN], "version", 0)
    path = Path(__file__).parent / "www"
    for name in ("epoch-clock-card.js",
                    "timer-clock-card.js",
                    "traeger-strat.js",
                    "traeger-sub-card.js",
                    "traeger-yaml-view.js",
                    "js-yaml.min.js"):
        # 1. Serve lovelace card
        await register_static_path(hass, "/traeger/" + name, str(path / name))
        # 2. Add card to resources
        await init_resource(hass, "/traeger/" + name, str(version))

    session = async_get_clientsession(hass)

    client = Traeger(hass, session, entry)

    await client.start(15)
    hass.data[DOMAIN][entry.entry_id] = client

    if client.grills is not None:
        await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    async def async_shutdown(event: Event):  # pylint: disable=unused-argument
        """Shut down the client."""
        _LOGGER.debug("Traeger 'async_shutdown'")
        await client.kill()

    entry.async_on_unload(
        hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STOP, async_shutdown))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Handle removal of an entry."""
    client = hass.data[DOMAIN][entry.entry_id]
    await client.kill()
    if unloaded := await hass.config_entries.async_unload_platforms(
            entry, PLATFORMS):
        hass.data[DOMAIN].pop(entry.entry_id)
    return unloaded
