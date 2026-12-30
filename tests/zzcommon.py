"""Common Test Functions"""

import asyncio
import copy
import json
import logging

from aiointercept import CallbackResult

from custom_components.traeger.const import GRILL_MODE

from .conftest import MQTTPORT
from .zzMockResp import api_commands, mqtt_msg

_LOGGER: logging.Logger = logging.getLogger(__package__)


async def client_connect(hass, client, grill_list):
    """Connect to MQTT Client"""
    # client.mqtt_client.ssl = False
    client.mqtt_client.port = MQTTPORT
    await client.mqtt_client.connect(
        grill_list,
        "wss://127.0.0.1/mqtt?1391charsWORTHofCreds",
    )
    await hass.async_block_till_done()
    while client.mqtt_client.state != 5:
        await asyncio.sleep(0.05)

    await client_publish(hass, client, copy.deepcopy(mqtt_msg))


async def client_publish(hass, client, msg, dly=0.05):
    """Publish to MQTT Client"""
    await asyncio.sleep(dly / 4)
    client.mqtt_client.mqtt_client.publish(
        "prod/thing/update/0123456789ab",
        json.dumps(msg).encode("utf-8"),
        qos=0,
    )
    await hass.async_block_till_done()
    await asyncio.sleep(dly)


async def client_disconnect(hass, client):
    """Disconnect from MQTT Client"""
    await hass.async_block_till_done()
    await client.mqtt_client.disconnect()
    await hass.async_block_till_done()
    await asyncio.sleep(0.1)


class CallbackAPI:
    """Callbacks for grill"""

    # pylint: disable=too-many-branches,too-many-statements,too-few-public-methods
    def __init__(self, traeger_client, http):
        self.traeger_client = traeger_client
        http.post(api_commands["url"], callback=self.callback, repeat=True)
        http.post(api_commands["urlg2"], callback=self.callback, repeat=True)

    def callback(self, url, **kwargs):
        """Setup API Callbacks"""
        end = str(url).rfind("/", 0)
        strt = str(url).rfind("/", 0, end)
        g_id = str(url)[strt + 1 : end]
        _LOGGER.warning(
            "Was at callbacks %s - %s - %s",
            url,
            kwargs["json"],
            g_id,
        )
        if g_id.lower() not in self.traeger_client.mqtt_client.grills_status:
            mqtt_msg_change = copy.deepcopy(mqtt_msg)
            mqtt_msg_change["thingName"] = g_id.lower()
            mqtt_msg_change["details"]["thingName"] = g_id.upper()
            mqtt_msg_change["details"]["thingNameLower"] = g_id.lower()
        else:
            mqtt_msg_change = self.traeger_client.mqtt_client.grills_status[
                g_id.lower()
            ]
        if mqtt_msg_change["status"]["cook_timer_complete"]:
            mqtt_msg_change["status"]["cook_timer_start"] = 0
            mqtt_msg_change["status"]["cook_timer_end"] = 0
            mqtt_msg_change["status"]["time"] = 0
            mqtt_msg_change["status"]["cook_timer_complete"] = 0
        if mqtt_msg_change["status"]["probe_alarm_fired"]:
            mqtt_msg_change["status"]["probe"] = 0
            mqtt_msg_change["status"]["acc"][0]["probe"]["set_temp"] = 0
            mqtt_msg_change["status"]["probe_alarm_fired"] = 0
        cmdsplit = kwargs["json"]["command"].split(",")
        if cmdsplit[0] == "11":
            mqtt_msg_change["status"]["set"] = int(cmdsplit[1])
            mqtt_msg_change["status"]["grill"] = int(cmdsplit[1]) / 2
        elif cmdsplit[0] == "12":
            mqtt_msg_change["status"]["time"] = 1577836800
            mqtt_msg_change["status"]["cook_timer_start"] = 1577836800
            mqtt_msg_change["status"]["cook_timer_end"] = 1577836800 + int(cmdsplit[1])
        elif kwargs["json"]["command"] == "13":
            mqtt_msg_change["status"]["time"] = 0
            mqtt_msg_change["status"]["cook_timer_start"] = 0
            mqtt_msg_change["status"]["cook_timer_end"] = 0
        elif cmdsplit[0] == "14":
            mqtt_msg_change["status"]["acc"][0]["probe"]["set_temp"] = int(cmdsplit[1])
            mqtt_msg_change["status"]["acc"][0]["probe"]["get_temp"] = (
                int(cmdsplit[1]) / 2
            )
            mqtt_msg_change["status"]["probe"] = int(cmdsplit[1]) / 2
        elif cmdsplit[0] == "120" and len(cmdsplit) == 4:
            # "command": "120,10,p0,120"
            acc_indx120 = 0
            acc120 = {}
            for acc120 in mqtt_msg_change["status"]["acc"]:
                if acc120["uuid"] == cmdsplit[2]:
                    break
                acc_indx120 += 1
            mqtt_msg_change["status"]["acc"][acc_indx120][acc120["type"]][
                "set_temp"
            ] = int(cmdsplit[3])
            mqtt_msg_change["status"]["acc"][acc_indx120][acc120["type"]][
                "get_temp"
            ] = int(cmdsplit[3]) / 2
        elif kwargs["json"]["command"] == "17":
            mqtt_msg_change["status"]["system_status"] = GRILL_MODE["CoolingDown"]
        elif kwargs["json"]["command"] == "18":
            mqtt_msg_change["status"]["keepwarm"] = 1
        elif kwargs["json"]["command"] == "19":
            mqtt_msg_change["status"]["keepwarm"] = 0
        elif kwargs["json"]["command"] == "20":
            mqtt_msg_change["status"]["smoke"] = 1
        elif kwargs["json"]["command"] == "21":
            mqtt_msg_change["status"]["smoke"] = 0
        elif cmdsplit[0] == "31" and len(cmdsplit) == 2:
            mqtt_msg_change["status"]["system_status"] = 7
            mqtt_msg_change["status"]["in_custom"] = 1
            mqtt_msg_change["status"]["current_cycle"] = int(cmdsplit[1])
            mqtt_msg_change["status"]["current_step"] = 1
        elif cmdsplit[0] == "32" and len(cmdsplit) == 2:
            #32,{slot}{numsteps}{units?}[steps 14 char]{Name}
            #    {temp:3}{smoke:1}{keepwarm:1}{usetimer:1}{timeset:5}{probetemp:3}
            steps = []
            if not mqtt_msg_change["custom_cook"]["cook_cycles"]:
                mqtt_msg_change["custom_cook"]["cook_cycles"] = [
                    {"slot_num": 0, "populated": 0},
                    {"slot_num": 1, "populated": 0},
                    {"slot_num": 2, "populated": 0},
                    {"slot_num": 3, "populated": 0},
                    {"slot_num": 4, "populated": 0},
                ]
            for i in range(3, int(cmdsplit[1][1:2])*14+3, 14):
                stp = cmdsplit[1][i:i+14]
                _LOGGER.warning("stepsplit: %s", stp)
                steps.append(
                    {
                        "set_temp": int(stp[0:3]),
                        "smoke": int(stp[3]),
                        "keepwarm": int(stp[4]),
                        "use_timer": int(stp[5]),
                        "time_set": int(stp[6:11]),
                        "probe_set_temp": int(stp[11:14]),
                        "step_num": len(steps)+1,
                    },
                )
            custstp = {
                "cycle_name": cmdsplit[1][int(cmdsplit[1][1:2])*14+3:],
                "num_steps": int(cmdsplit[1][1:2]),
                "populated": 1,
                "slot_num": int(cmdsplit[1][0]),
                "steps": steps
            }
            mqtt_msg_change["custom_cook"]["cook_cycles"][int(cmdsplit[1][0])] = custstp
        elif cmdsplit[0] == "33" and len(cmdsplit) == 2:
            custcook = []
            if not mqtt_msg_change["custom_cook"]["cook_cycles"]:
                custcook = [
                    {"slot_num": 0, "populated": 0},
                    {"slot_num": 1, "populated": 0},
                    {"slot_num": 2, "populated": 0},
                    {"slot_num": 3, "populated": 0},
                    {"slot_num": 4, "populated": 0},
                ]
            else:
                custcook = mqtt_msg_change["custom_cook"]["cook_cycles"]
                custcook[int(cmdsplit[1])] = {"slot_num": int(cmdsplit[1]), "populated": 0}
            mqtt_msg_change["custom_cook"]["cook_cycles"] = custcook
        elif kwargs["json"]["command"] == "34":
            mqtt_msg_change["status"]["system_status"] = 6
            mqtt_msg_change["status"]["in_custom"] = 0
            mqtt_msg_change["status"]["current_cycle"] = 0
            mqtt_msg_change["status"]["current_step"] = 0
        else:
            return CallbackResult(status=404, payload=None)
        # Publish Change
        self.traeger_client.mqtt_client.mqtt_client.publish(
            f"prod/thing/update/{g_id.lower()}",
            json.dumps(mqtt_msg_change).encode("utf-8"),
            qos=1,
        )
        return CallbackResult(status=200, payload=None)
