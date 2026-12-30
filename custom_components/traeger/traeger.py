"""
Library to interact with traeger grills

Copyright 2020 by Keith Baker All rights reserved.
This file is part of the traeger python library,
and is released under the "GNU GENERAL PUBLIC LICENSE Version 2".
Please see the LICENSE file that should have been included as part of this package.
"""

import asyncio
import json
import logging
import random
import socket
import ssl
import time
import urllib

import aiohttp
import async_timeout
import homeassistant.const
from homeassistant.components.mqtt.async_client import AsyncMQTTClient
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from paho.mqtt import client as mqtt

from .const import CMD_RATE_LMT, GRILL_MODE, USER_AGENT

_LOGGER: logging.Logger = logging.getLogger(__package__)

MAX_RETRY_DELAY = 900  # Seconds. Upper limit for retry backoff.


class Traeger:  #pylint: disable=too-many-public-methods,too-many-instance-attributes
    """Traeger API Wrapper"""

    # pylint: disable=dangerous-default-value,too-many-arguments,too-many-positional-arguments
    def __init__(self, hass, request_library, cfgentry):
        if isinstance(cfgentry, dict):
            #JSON DICT Pass for non Config'd entries.
            cfgdata = cfgentry
            self.entry = None
        else:
            cfgdata = cfgentry.data
            self.entry = cfgentry
        self.api = {
            "username": cfgdata.get("username", ""),
            "password": cfgdata.get("password", ""),
            "api_token": cfgdata.get("api_token", ""),
            "api_expires": cfgdata.get("api_expires", 0),
            "api_refresh": cfgdata.get("api_refresh", ""),
            "mqtt_url_expires": cfgdata.get("mqtt_url_expires", 0),
            "mqtt_url_time": cfgdata.get("mqtt_url_time", 0),
            "mqtt_url": cfgdata.get("mqtt_url", ""),
            "mqtt_clientid": cfgdata.get("mqtt_clientid", ""),
            "grills": cfgdata.get("grills", []),
            "timeout": 10,
        }

        self.hass = hass
        self.request = request_library

        self.loop_task = None
        self.main_failures = 0
        self._main_lock = asyncio.Lock()
        self._generation = 0  # kill() adds 1. A running main() then stops.
        self.min_dly = 30
        self.grill_callbacks = {}
        self.apicalls = 0
        self.cmdhist = {}


        self.grills = [{"thingName": grill} for grill in self.api["grills"]]
        self.mqtt_client = TraegerMQTTClient(self.hass,
                                             self.sync_grill_callback,
                                             self.sync_mqtt_connect_fail,
                                             self.api["mqtt_clientid"])
        self.entities = {}
        self.notify = dict.fromkeys(cfgdata.get("notify_list",[]))

    def __token_remaining(self):
        """Report remaining token time."""
        return self.api['api_expires'] - time.time()

    async def do_cognito(self):
        """Intial API Login"""
        _LOGGER.debug("Requesting a new API token")
        return await self.api_wrapper(
            "post",
            "https://auth-api.iot.traegergrills.io/tokens",
            data={"password": self.api["password"], "username": self.api["username"]},
            headers={"content-type": "application/json", "user-agent": USER_AGENT},
        )

    async def do_token_refresh(self):
        """API Token Refresh"""
        _LOGGER.debug("Refreshing API token")
        return await self.api_wrapper(
            "post",
            "https://auth-api.iot.traegergrills.io/tokens/refresh",
            data={"refreshToken": self.api["api_refresh"]},
            headers={"content-type": "application/json", "user-agent": USER_AGENT},
        )

    async def __refresh_token(self):
        """Refresh Token if expiration is soon."""
        if self.__token_remaining() < 5:
            request_time = time.time()
            response = await self.do_cognito()
            _LOGGER.debug("Do Cognito Response: %s", response)
            try:
                self.api['api_expires'] = response["expiresIn"] + request_time
                self.api['api_token'] = response["idToken"]
                self.api['api_refresh'] = response["refreshToken"]
            except Exception as exception:  # pylint: disable=broad-except
                _LOGGER.error(
                    "We had an exception: %s \n \
                Do Cognito Response: %s", exception, response)
                return
        elif self.__token_remaining() < 3600 and self.api['api_refresh'] != "":
            request_time = time.time()
            response = await self.do_token_refresh()
            _LOGGER.debug("Do Token Refresh Response: %s", response)
            try:
                self.api['api_expires'] = response["expiresIn"] + request_time
                self.api['api_token'] = response["idToken"]
            except Exception as exception:  # pylint: disable=broad-except
                _LOGGER.error(
                    "We had an exception: %s \n \
                Do Token Refresh Response: %s", exception, response)
                self.api['api_refresh'] = ""
                self.api['api_expires'] = request_time
                await asyncio.sleep(
                    random.uniform(self.api["timeout"], self.api["timeout"] * 2)
                )
                await self.__refresh_token()
                return
        else:
            _LOGGER.info("Reuse Existing Token")
            return
        if self.entry:
            new_data = {
                **self.entry.data,
                "api_token": self.api["api_token"],
                "api_expires": self.api["api_expires"],
                "api_refresh": self.api["api_refresh"],
            }
            self.hass.config_entries.async_update_entry(
                self.entry, data=new_data,
            )

    async def get_user_data(self):
        """Get User Data."""
        await self.__refresh_token()
        return await self.api_wrapper(
            "get",
            "https://mobile-iot-api.iot.traegergrills.io/users/self",
            headers={
                "authorization": self.api["api_token"],
                "content-type": "application/json",
                "user-agent": USER_AGENT,
            },
        )

    async def get_glist(self, grills):
        """GetGrill as simple List"""
        glist = []
        for grill in grills:
            glist.append(grill["thingName"])
        return glist

    def sync__send_command(self, thingname: str, command: str, ifnotcooking=False):
        """Do Grill Command"""
        if (
            GRILL_MODE["Igniting"] <=
            self.get_mqtt_msg_for_grill(thingname).get("status", {}).get("system_status", 0)
            <= GRILL_MODE["Cook_Custom"] or ifnotcooking
        ):
            cmd = command.split(",")[0]
            if cmd in self.cmdhist and self.cmdhist[cmd] + CMD_RATE_LMT.get(cmd,10) >= time.time():
                return "ratelimit"
            asyncio.run_coroutine_threadsafe(self.__send_command(thingname, command),
                                            self.hass.loop)
            self.cmdhist[cmd] = time.time()
            return "ok"
        return "wrong grill state"

    async def __send_command(self, thingname, command):
        """
        Send Grill Commands to API.
        Command are via API and not MQTT.
        """
        _LOGGER.debug("Send Command Topic: %s, Send Command: %s", thingname,
                      command)
        await self.__refresh_token()
        api_url = "https://mobile-iot-api.iot.traegergrills.io"
        await self.api_wrapper(
            "post_raw",
            f"{api_url}/things/{thingname}/commands",
            data={"command": command},
            headers={
                "authorization": self.api["api_token"],
                "content-type": "application/json",
                "accept-language": "en-US",
                "user-agent": USER_AGENT,
            },
        )

    async def set_temperature(self, thingname, temp):
        """Set Grill Temp Setpoint"""
        await self.__send_command(thingname, f"11,{temp}")

    async def set_probe_temperature(self, thingname, temp, sensor_id=None):
        """Set Probe Temp Setpoint."""
        # await self.__send_command(thingname, f"14,{temp}")
        await self.__send_command(thingname, f"120,10,{sensor_id},{temp}")

    async def set_switch(self, thingname, switchval):
        """Set Binary Switch"""
        await self.__send_command(thingname, str(switchval))

    async def shutdown_grill(self, thingname):
        """Request Grill Shutdown"""
        await self.__send_command(thingname, "17")

    async def set_timer_sec(self, thingname, time_s):
        """Set Timer in Seconds"""
        await self.__send_command(thingname, f"12,{time_s:05d}")

    async def reset_timer(self, thingname):
        """Reset Timer"""
        await self.__send_command(thingname, "13")

    async def update_grills(self):
        """Get an update of available grills"""
        myjson = await self.get_user_data()
        try:
            self.grills = myjson["things"]
            self.hass.config_entries.async_update_entry(
                self.entry, data={**self.entry.data, "grills": await self.get_glist(self.grills)}
            )
        except Exception as exception:  # pylint: disable=broad-except
            _LOGGER.error(
                "We had an exception: %s \n \
            User Data Response: %s", exception, myjson)

    def get_grills(self):
        """Get Grills from Class."""
        return self.grills

    def set_callback_for_grill(self, grill_id, callback):
        """Add to grill callbacks"""
        if grill_id not in self.grill_callbacks:
            self.grill_callbacks[grill_id] = []
        self.grill_callbacks[grill_id].append(callback)

    def sync_grill_callback(self, grill_id: str):
        """Do Grill Callbacks"""
        asyncio.run_coroutine_threadsafe(self.grill_callback(grill_id),
                                         self.hass.loop)

    async def grill_callback(self, grill_id):
        """Do Grill Callbacks"""
        if grill_id in self.grill_callbacks:
            for callback in self.grill_callbacks[grill_id]:
                #_LOGGER.debug(f"Print: {callback}")
                callback()

    def sync_mqtt_connect_fail(self, mode: str):
        """Handle failed mqtt connection"""
        asyncio.run_coroutine_threadsafe(self.mqtt_connect_fail(mode), self.hass.loop)

    async def mqtt_connect_fail(self, mode):
        """Handle failed mqtt connection"""
        _LOGGER.info("MQTT Connect Failed: %s", mode)
        match mode:
            case "RefreshURL":
                self.api["mqtt_url_expires"] = time.time()
                await self.disconnect(False)
                self.__reschedule(
                    random.uniform(self.api["timeout"], self.api["timeout"] * 2)
                )
            case "Wait":
                await self.disconnect(True)
            case "Kill":
                await self.kill()

    def sync_grill_get_entity(self, unique_id):
        """Return Entity from fixed UniqueId"""
        return self.entities.get(unique_id, unique_id)

    async def get_entities(self):
        """Load current Entites Tags"""
        entity_registry = er.async_get(self.hass)
        for entity_id in self.hass.states.async_entity_ids():
            entity_entry = entity_registry.async_get(entity_id)
            if not entity_entry:
                continue
            if entity_entry.platform == "traeger":
                self.entities[entity_entry.unique_id] = entity_id
        _LOGGER.debug("Entities: %s", json.dumps(self.entities))
        registry = dr.async_get(self.hass)
        config_entries = self.hass.config_entries.async_entries("mobile_app")
        for entry in config_entries:
            entry_devices = dr.async_entries_for_config_entry(registry, entry.entry_id)
            for dev in entry_devices:
                if dev.id in list(self.notify):
                    _LOGGER.debug(
                        "MobileApp EntId: %s - %s - %s",
                        dev.id,
                        dev.name,
                        dev.manufacturer,
                    )
                    self.notify[dev.id] = {"name": dev.name, "manu": dev.manufacturer}
        _LOGGER.debug("Notify targets: %s", json.dumps(self.notify))

    def __mqtt_url_remaining(self):
        """Available MQTT time left."""
        return self.api['mqtt_url_expires'] - time.time()

    async def refresh_mqtt_url(self):
        """
        Update MQTT Token.
        Return True when a usable MQTT URL is available.
        """
        await self.__refresh_token()
        success = True
        if self.__mqtt_url_remaining() < 60:
            success = False
            try:
                myjson = {}
                mqtt_request_time = time.time()
                myjson = await self.api_wrapper(
                    "post",
                    "https://mobile-iot-api.iot.traegergrills.io/mqtt-connections",
                    headers={
                        "Authorization": self.api["api_token"],
                        "user-agent": USER_AGENT,
                    },
                )
                self.api['mqtt_url_expires'] = myjson["expirationSeconds"] + \
                    mqtt_request_time
                self.api['mqtt_url'] = myjson["signedUrl"]
                self.api['mqtt_url_time'] = mqtt_request_time
                success = True
            except KeyError as exception:
                _LOGGER.error("Key Error Failed to Parse MQTT URL %s - %s",
                              myjson, exception)
            except Exception as exception:  # pylint: disable=broad-except
                _LOGGER.error("Other Error Failed to Parse MQTT URL %s - %s",
                              myjson, exception)
        _LOGGER.debug("MQTT URL:%s Expires @:%s", self.api['mqtt_url'],
                      self.api['mqtt_url_expires'])
        if self.entry and success:
            new_data = {
                **self.entry.data,
                "mqtt_url_expires": self.api['mqtt_url_expires'],
                "mqtt_url_time": self.api['mqtt_url_time'],
                "mqtt_url": self.api['mqtt_url'],
            }
            self.hass.config_entries.async_update_entry(
                self.entry, data=new_data,
            )
        return success

    async def __get_mqtt_client(self):
        """Setup the MQTT Client and let HA deal with it."""
        _LOGGER.debug("Connect Client")
        await self.mqtt_client.connect(self.grills, self.api['mqtt_url'])
        if self.entry and self.mqtt_client.clientid != self.api["mqtt_clientid"]:
            _LOGGER.info(
                "Set mqtt clientID: %s != %s",
                self.mqtt_client.clientid,
                self.api["mqtt_clientid"],
            )
            self.api["mqtt_clientid"] = self.mqtt_client.clientid
            new_data = {
                **self.entry.data,
                "mqtt_clientid": self.mqtt_client.clientid,
            }
            self.hass.config_entries.async_update_entry(
                self.entry, data=new_data,
            )

    def get_mqtt_msg_for_grill(self, thingname):
        """Get specifics of status"""
        if thingname not in self.mqtt_client.grills_status:
            return {}
        return self.mqtt_client.grills_status[thingname]

    def get_state_for_device(self, thingname):
        """Get specifics of status"""
        if thingname not in self.mqtt_client.grills_status:
            return None
        return self.mqtt_client.grills_status[thingname]["status"]

    def get_cloudconnect(self, thingname):
        """Indicate wheather MQTT is connected."""
        if thingname not in self.mqtt_client.grills_status:
            return False
        return self.mqtt_client.state == 5

    def get_units_for_device(self, thingname):
        """Parse what units the grill is operating in."""
        if thingname not in self.mqtt_client.grills_status:
            return homeassistant.const.UnitOfTemperature.FAHRENHEIT
        if self.mqtt_client.grills_status[thingname]["status"]["units"] == 0:
            return homeassistant.const.UnitOfTemperature.CELSIUS
        return homeassistant.const.UnitOfTemperature.FAHRENHEIT

    def get_details_for_accessory(self, thingname, accessory_id):
        """Get Details for Probes"""
        state = self.get_state_for_device(thingname)
        if state is None:
            return None
        for accessory in state["acc"]:
            if accessory["uuid"] == accessory_id:
                return accessory
        return None

    async def start(self, delay):
        """
        This is the entry point to start MQTT connect.
        It does have a delay before doing MQTT connect to
        allow HA to finish starting up before lauching MQTT.
        """
        if not self.grills:
            await self.update_grills()
        self.schedule_main(delay)

    def schedule_main(self, delay):
        """
        Schedule main() to run in delay seconds.
        Cancel the pending run first, so only one loop exists.
        Use this to reconnect without fetching the grill list again.
        """
        self.__reschedule(delay)

    def __reschedule(self, delay):
        """Replace the pending main() run."""
        if self.loop_task is not None:
            self.loop_task.cancel()
        _LOGGER.info("Call_Later in: %s seconds.", delay)
        self.loop_task = self.hass.loop.call_later(delay, self.__syncmain)

    def __syncmain(self):
        """
        Small wrapper to switch from the call_later def back to the async loop
        """
        _LOGGER.debug("@Call_Later SyncMain CreatingTask for async Main.")
        self.hass.async_create_task(self.main())

    async def main(self):
        """
        This is the loop that keeps the tokens updated.
        Only one run is active at a time.
        When the MQTT URL request fails, the delay doubles on each failure
        (min_dly, 2*min_dly, ... up to MAX_RETRY_DELAY) so a failing API
        is not requested every min_dly seconds.
        """
        if self.grills:
            async with self._main_lock:
                await self.__main()

    async def __main(self):
        """Body of main(). Call only with _main_lock held."""
        generation = self._generation
        _LOGGER.debug("Current Main Loop Time: %s", time.time())
        _LOGGER.debug(
            "MQTT Logger Token Time Remaining:%s MQTT Time Remaining:%s",
            self.__token_remaining(), self.__mqtt_url_remaining())
        url_ok = True
        if self.mqtt_client.state == 0 and time.time() - self.api["mqtt_url_time"] >= 300:
            self.api["mqtt_url_expires"] = time.time() #ClearURL Expiration
        if self.__mqtt_url_remaining() < 60:
            # Get the new URL first. Keep the current connection if it fails.
            url_ok = await self.refresh_mqtt_url()
            if url_ok and generation == self._generation:
                if self.mqtt_client.loop_running:
                    await self.mqtt_client.disconnect()
                if generation == self._generation:  # kill() may run during disconnect.
                    await self.__get_mqtt_client()
        elif self.mqtt_client.state == 0 and generation == self._generation:
            await self.__get_mqtt_client()
        if url_ok:
            self.main_failures = 0
            delay = max(self.__mqtt_url_remaining(), self.min_dly)
        else:
            self.main_failures += 1
            delay = min(self.min_dly * 2**(self.main_failures - 1),
                        MAX_RETRY_DELAY)
            _LOGGER.warning(
                "MQTT URL (failure #%s). Retry in %s seconds.",
                self.main_failures, delay)
        if generation != self._generation:
            _LOGGER.debug("Task generation changed. Not scheduling again.")
            return  # kill() ran during this run. Do not schedule again.
        self.__reschedule(delay)
        await self.get_entities()

    async def kill(self):
        """This terminates the main loop and shutsdown the MQTT."""
        self._generation += 1  # Stop a running main() from scheduling again.
        if self.loop_task is not None:
            _LOGGER.info("Cancel Task")
            _LOGGER.debug("Task Info: %s", self.loop_task)
            self.loop_task.cancel()
            _LOGGER.debug("Task Info: %s TaskCancelled Status: %s",
                          self.loop_task, self.loop_task.cancelled())
            self.loop_task = None
        # After an unexpected drop, state is 0 but paho's loop thread is still
        # running and reconnecting. Stop it too.
        if self.mqtt_client.loop_running:
            await self.disconnect()
        else:
            _LOGGER.info("Client Was not Connected?")

    async def disconnect(self, markunavail = True):
        """Client Disconnect with optional mark unavail"""
        _LOGGER.info("Stopping MQTT")
        await self.mqtt_client.disconnect()
        if markunavail:
            for grill in self.grills:  #Mark the grill(s) disconnected so they report unavail.
                grill_id = grill[
                    "thingName"]  #Also hit the callbacks to update HA
                if grill_id in self.mqtt_client.grills_status:
                    self.mqtt_client.grills_status[grill_id]["status"][
                        "connected"] = False
                    await self.grill_callback(grill_id)

    # pylint: disable=dangerous-default-value
    async def api_wrapper(self,
                          method: str,
                          url: str,
                          data=None,
                          headers=None) -> dict:
        """Get information from the API."""
        self.apicalls += 1
        if data is None:
            data = {}
        if headers is None:
            headers = {}
        try:
            async with async_timeout.timeout(self.api["timeout"]):
                if method == "get":
                    response = await self.request.get(url, headers=headers)
                    data = json.loads(await response.read())
                elif method == "post_raw":
                    response = await self.request.post(url, headers=headers, json=data)
                    data = await response.read()
                    data = {}
                elif method == "post":
                    response = await self.request.post(url, headers=headers, json=data)
                    data = json.loads(await response.read())
                if response.status >= 400:
                    _LOGGER.error(
                        "Command to %s returned HTTP %s", url, response.status
                    )
                if not isinstance(data, (dict, list)):
                    raise TypeError("Valid JSON, but not a JSON Object or Array")
                return data
        except TimeoutError as exception:
            _LOGGER.error("Timeout error fetching information from %s - %s",
                          url, exception)
            return {}
        except TypeError as exception:
            _LOGGER.error("Error parsing information from %s - %s", url,
                          exception)
            return {}
        except (aiohttp.ClientError, socket.gaierror) as exception:
            _LOGGER.error("Error fetching information from %s - %s", url,
                          exception)
            return {}
        except Exception as exception:  # pylint: disable=broad-except
            _LOGGER.error("Something really wrong happend! - %s", exception)
            return {}


class TraegerMQTTClient:
    """Traeger MQTT Wrapper"""
    #0=Disabled;1=Connecting;2=ConnectFail;3=Connecte d;4=Subscribing;5=Subscribed;6=Disconnecting
    # pylint: disable=unused-argument,too-many-instance-attributes,too-many-arguments,too-many-positional-arguments
    def __init__(self, hass, callback, mqtt_connect_fail=None, clientid=""):
        self.state = 0 #Disabled
        self.loop_running = False  # True from loop_start() until loop_stop().
        self.grills_status = {}
        self.context = None
        self.ssl = True
        self.port = 443
        self.msgcount = 0
        self.confail = 0
        self.maxconfail = 4
        self.timeout = 5

        self._hass = hass
        self._grills = {}

        self.grill_callback = callback
        self.mqtt_connect_fail = mqtt_connect_fail

        self.clientid = clientid
        _LOGGER.info("MQTTclientid %s", self.clientid)
        self.mqtt_client = AsyncMQTTClient(
            mqtt.CallbackAPIVersion.VERSION2,
            transport="websockets",
            protocol=mqtt.MQTTv5,
            client_id=self.clientid,
        )
        self.mqtt_client.on_connect = self._mqtt_onconnect
        self.mqtt_client.on_connect_fail = self._mqtt_onconnect_fail
        self.mqtt_client.on_subscribe = self._mqtt_onsubscribe
        self.mqtt_client.on_message = self.mqtt_onmessage
        self.mqtt_client.on_publish = self._mqtt_onpublish  #Only Tests uses this.
        self.mqtt_client.on_disconnect = self._mqtt_ondisconnect
        if _LOGGER.level <= 10:  #Add these callbacks only if our logging is Debug or less.
            self.mqtt_client.enable_logger(_LOGGER)
            self.mqtt_client.on_socket_close = self._mqtt_onsocketclose
            self.mqtt_client.on_socket_unregister_write = self._mqtt_onsocketunregisterwrite

        self.mqtt_client.reconnect_delay_set(min_delay=10, max_delay=160)

    async def connect(self,
                      grills,
                      mqtt_url) -> None:
        """Call Connect"""
        self.state = 1 #Connecting
        self._grills = grills
        if self.ssl and self.context is None:
            self.context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
            self.context.check_hostname = False
            self.context.verify_mode = ssl.CERT_NONE
            self.mqtt_client.tls_set_context(self.context)
        mqtt_parts = urllib.parse.urlparse(mqtt_url)
        headers = {
            "Host": mqtt_parts.netloc
        }
        self.mqtt_client.ws_set_options(
            path=f"{mqtt_parts.path}?{mqtt_parts.query}", headers=headers)
        self.mqtt_client.connect_async(mqtt_parts.netloc, self.port, keepalive=300)
        _LOGGER.debug("Starting Traeger MQTT Class")
        self.mqtt_client.loop_start()
        self.loop_running = True
        _LOGGER.debug("Started Traeger MQTT Class")
        try:
            async with async_timeout.timeout(self.timeout):
                while self.state not in [3, 4, 5]:  # Wait for mqtt to be connected
                    await asyncio.sleep(0.1)
        except TimeoutError as exception:
            _LOGGER.warning("Failed to connect MQTT..continue...%s", exception)

    async def disconnect(self) -> None:
        """Call disconnect"""
        _LOGGER.debug("Stopping Traeger MQTT Class")
        self.state = 6 #Disconnecting
        self._hass.async_add_executor_job(self.mqtt_client.disconnect)
        _LOGGER.debug("Added disconnect to executor job (thread)")
        try:
            async with async_timeout.timeout(self.timeout):
                while (
                    self.state
                    and self.mqtt_client.is_connected()
                ):  # Wait for disconnect to finish
                    await asyncio.sleep(0.1)
        except TimeoutError as exception:
            _LOGGER.error("Failed to disconnect MQTT..continue: %s", exception)
        if self.loop_running:
            # loop_stop() joins paho's thread, which can take a second. Keep it
            # off the event loop.
            await self._hass.async_add_executor_job(self.mqtt_client.loop_stop)
            self.loop_running = False
        self.state = 0 #Disabled

    def _mqtt_onconnect(self, client, userdata, flags, reason_code, properties):
        """MQTT on_connect"""
        self.state = 3 #Connected
        self.msgcount += 1
        self.confail = 0
        self.clientid = str(
            getattr(properties, "AssignedClientIdentifier", self.clientid)
        ).replace("$GEN/", "")
        # paho keeps the id it was created with. Give it the assigned id so
        # reconnects in this session reuse it.
        client._client_id = self.clientid.encode("utf-8")  # pylint: disable=protected-access
        _LOGGER.debug("MQTTonConnectclientid %s", self.clientid)
        _LOGGER.debug(
            "OnConnect Callback. Client:%s userdata:%s flags:%s rc:%s prop:%s",
            client,
            userdata,
            flags,
            reason_code,
            properties,
        )
        topics = []
        for grill in self._grills:
            topics.append((f"prod/thing/update/{grill['thingName']}", 0))
        if topics:
            _LOGGER.debug("Subscribe To: %s", topics)
            self.state = 4 #Subscribing
            client.subscribe(topics)

    def _mqtt_onconnect_fail(self, client, userdata):
        """MQTT on_connect"""
        self.state = 2  # ConnectFail
        self.confail += 1
        _LOGGER.debug("OnConnectFail Callback. Client:%s userdata:%s", client, userdata)
        if self.confail < self.maxconfail:
            _LOGGER.info(
                "MQTT Reconnect attempt v1 %s/%s failed", self.confail, self.maxconfail
            )
        elif self.confail == self.maxconfail:
            _LOGGER.warning(
                "MQTT Reconnect attempt v1 %s/%s failed...Refresh URL.",
                self.confail,
                self.maxconfail,
            )
            if self.mqtt_connect_fail:
                self.mqtt_connect_fail("RefreshURL")
        elif self.maxconfail < self.confail < self.maxconfail * 2:
            _LOGGER.warning(
                "MQTT Reconnect attempt v2 %s/%s failed",
                self.confail,
                self.maxconfail * 2,
            )
        elif self.confail == self.maxconfail * 2:
            _LOGGER.error(
                "MQTT Reconnect attempt v2 %s/%s failed...pass to next mqtt refresh",
                self.confail,
                self.maxconfail * 2,
            )
            if self.mqtt_connect_fail:
                self.mqtt_connect_fail("Wait")
        elif self.maxconfail * 2 < self.confail < self.maxconfail * 3:
            _LOGGER.warning(
                "MQTT Reconnect attempt v3 %s/%s failed",
                self.confail,
                self.maxconfail * 3,
            )
        else:
            _LOGGER.error(
                "MQTT Reconnect attempt v3 %s/%s failed...kill",
                self.confail,
                self.maxconfail * 3,
            )
            if self.mqtt_connect_fail:
                self.mqtt_connect_fail("Kill")

    def _mqtt_ondisconnect(self, client, userdata, flags, reason_code, properties):
        """MQTT on_undisconnect"""
        self.state = 0 #Disabled
        _LOGGER.debug(
            "OnDisconnect Callback. Client:%s userdata:%s flags:%s rc:%s prop:%s",
            client,
            userdata,
            flags,
            reason_code,
            properties,
        )

    def mqtt_onmessage(self, client, userdata, message):
        """MQTT on_message"""
        self.msgcount += 1
        _LOGGER.debug(
            "OnMessage Callback. Client:%s userdata:%s\n\
                grill_message: message.topic = %s, message.payload = %s",
            client,
            userdata,
            message.topic,
            message.payload,
        )
        if message.topic.startswith("prod/thing/update/"):
            grill_id = message.topic[len("prod/thing/update/"):]
            try:
                self.grills_status[grill_id] = json.loads(message.payload)
            except ValueError as e:
                _LOGGER.error(
                    "json.loads = %s = grill_message: message.topic = %s, message.payload = %s",
                    e, message.topic, message.payload)
                return
            self.grill_callback(grill_id)

    def _mqtt_onpublish(self, client, userdata, mid, reason_codes, properties):
        """MQTT on_publish"""
        _LOGGER.debug("OnPublish Callback. Client:%s userdata:%s mid:%s rc:%s prop:%s",
                      client, userdata, mid, reason_codes, properties)

    def _mqtt_onsubscribe(self, client, userdata, mid, reason_codes, properties):
        """MQTT on_subscribe"""
        self.state = 5 #Subscribed
        self.msgcount += 1
        _LOGGER.debug("OnSubscribe Callback. Client:%s userdata:%s mid:%s rc:%s prop:%s",
                      client, userdata, mid, reason_codes, properties)

    def _mqtt_onsocketclose(self, client, userdata, sock):
        """MQTT on_socketclose"""
        _LOGGER.debug("Sock.Clse.Report...Client: %s UserData: %s Sock: %s",
                      client, userdata, sock)

    def _mqtt_onsocketunregisterwrite(self, client, userdata, sock):
        """MQTT on_socketunregwrite"""
        _LOGGER.debug("Sock.UnRg.Write....Client: %s UserData: %s Sock: %s",
                      client, userdata, sock)
