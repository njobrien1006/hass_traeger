import { describe, it, expect, vi } from 'vitest';
import { TraegerSStrategy, TraegerDStrategy, TraegerVStrategy } from '../../../custom_components/traeger/www/traeger-strat.js';

const mockEntities = [
    {
        "config_entry_id": "config_entry_id1",
        "device_id": "device_id1",
        "platform": "traeger",
        "entity_category": null,
        "disabled_by": null,
        "entity_id": "climate.traeger_0123456789ab_climate",
        "unique_id": "0123456789ab_climate"
    },
    {
        "config_entry_id": "config_entry_id1",
        "device_id": "device_id1",
        "platform": "traeger",
        "entity_category": null,
        "disabled_by": null,
        "entity_id": "sensor.traeger_0123456789ab_ambient_temperature",
        "unique_id": "0123456789ab_ambient"
    },
    {
        "config_entry_id": "config_entry_id1",
        "device_id": "device_id1",
        "platform": "traeger",
        "entity_category": "diagnostic",
        "disabled_by": null,
        "entity_id": "sensor.traeger_0123456789ab_grill_connected",
        "unique_id": "0123456789ab_connected"
    },
    {
        "config_entry_id": "config_entry_id1",
        "device_id": "device_id1",
        "platform": "traeger",
        "entity_category": "diagnostic",
        "disabled_by": null,
        "entity_id": "sensor.traeger_0123456789ab_cook_id",
        "unique_id": "0123456789ab_cook_id"
    },
    {
        "config_entry_id": "config_entry_id1",
        "device_id": "device_id1",
        "platform": "traeger",
        "entity_category": null,
        "disabled_by": null,
        "entity_id": "sensor.traeger_0123456789ab_cook_timer_end",
        "unique_id": "0123456789ab_cook_timer_end"
    },
    {
        "config_entry_id": "config_entry_id1",
        "device_id": "device_id1",
        "platform": "traeger",
        "entity_category": null,
        "disabled_by": null,
        "entity_id": "sensor.traeger_0123456789ab_cook_timer_start",
        "unique_id": "0123456789ab_cook_timer_start"
    },
    {
        "config_entry_id": "config_entry_id1",
        "device_id": "device_id1",
        "platform": "traeger",
        "entity_category": "diagnostic",
        "disabled_by": null,
        "entity_id": "sensor.traeger_0123456789ab_current_cycle",
        "unique_id": "0123456789ab_current_cycle"
    },
    {
        "config_entry_id": "config_entry_id1",
        "device_id": "device_id1",
        "platform": "traeger",
        "entity_category": "diagnostic",
        "disabled_by": null,
        "entity_id": "sensor.traeger_0123456789ab_current_step",
        "unique_id": "0123456789ab_current_step"
    },
    {
        "config_entry_id": "config_entry_id1",
        "device_id": "device_id1",
        "platform": "traeger",
        "entity_category": "diagnostic",
        "disabled_by": null,
        "entity_id": "sensor.traeger_0123456789ab_errors",
        "unique_id": "0123456789ab_errors"
    },
    {
        "config_entry_id": "config_entry_id1",
        "device_id": "device_id1",
        "platform": "traeger",
        "entity_category": null,
        "disabled_by": null,
        "entity_id": "sensor.traeger_0123456789ab_pellet_level",
        "unique_id": "0123456789ab_pellet_level"
    },
    {
        "config_entry_id": "config_entry_id1",
        "device_id": "device_id1",
        "platform": "traeger",
        "entity_category": "diagnostic",
        "disabled_by": null,
        "entity_id": "sensor.traeger_0123456789ab_server_status",
        "unique_id": "0123456789ab_server_status"
    },
    {
        "config_entry_id": "config_entry_id1",
        "device_id": "device_id1",
        "platform": "traeger",
        "entity_category": "diagnostic",
        "disabled_by": null,
        "entity_id": "sensor.traeger_0123456789ab_sys_timer_end",
        "unique_id": "0123456789ab_sys_timer_end"
    },
    {
        "config_entry_id": "config_entry_id1",
        "device_id": "device_id1",
        "platform": "traeger",
        "entity_category": "diagnostic",
        "disabled_by": null,
        "entity_id": "sensor.traeger_0123456789ab_sys_timer_start",
        "unique_id": "0123456789ab_sys_timer_start"
    },
    {
        "config_entry_id": "config_entry_id1",
        "device_id": "device_id1",
        "platform": "traeger",
        "entity_category": "diagnostic",
        "disabled_by": null,
        "entity_id": "sensor.traeger_0123456789ab_grill_time",
        "unique_id": "0123456789ab_time"
    },
    {
        "config_entry_id": "config_entry_id1",
        "device_id": "device_id1",
        "platform": "traeger",
        "entity_category": "diagnostic",
        "disabled_by": null,
        "entity_id": "sensor.traeger_0123456789ab_auger_runtime",
        "unique_id": "0123456789ab_auger"
    },
    {
        "config_entry_id": "config_entry_id1",
        "device_id": "device_id1",
        "platform": "traeger",
        "entity_category": "diagnostic",
        "disabled_by": null,
        "entity_id": "sensor.traeger_0123456789ab_fan_runtime",
        "unique_id": "0123456789ab_fan"
    },
    {
        "config_entry_id": "config_entry_id1",
        "device_id": "device_id1",
        "platform": "traeger",
        "entity_category": "diagnostic",
        "disabled_by": null,
        "entity_id": "sensor.traeger_0123456789ab_grill_runtime",
        "unique_id": "0123456789ab_runtime"
    },
    {
        "config_entry_id": "config_entry_id1",
        "device_id": "device_id1",
        "platform": "traeger",
        "entity_category": "diagnostic",
        "disabled_by": null,
        "entity_id": "sensor.traeger_0123456789ab_hotrod_runtime",
        "unique_id": "0123456789ab_hotrod"
    },
    {
        "config_entry_id": "config_entry_id1",
        "device_id": "device_id1",
        "platform": "traeger",
        "entity_category": "diagnostic",
        "disabled_by": null,
        "entity_id": "sensor.traeger_0123456789ab_cook_cycle",
        "unique_id": "0123456789ab_cook_cycles"
    },
    {
        "config_entry_id": "config_entry_id1",
        "device_id": "device_id1",
        "platform": "traeger",
        "entity_category": "diagnostic",
        "disabled_by": null,
        "entity_id": "sensor.traeger_0123456789ab_ignite_fail_count",
        "unique_id": "0123456789ab_ignite_fail"
    },
    {
        "config_entry_id": "config_entry_id1",
        "device_id": "device_id1",
        "platform": "traeger",
        "entity_category": "diagnostic",
        "disabled_by": null,
        "entity_id": "sensor.traeger_0123456789ab_overheat_count",
        "unique_id": "0123456789ab_overheat"
    },
    {
        "config_entry_id": "config_entry_id1",
        "device_id": "device_id1",
        "platform": "traeger",
        "entity_category": "diagnostic",
        "disabled_by": null,
        "entity_id": "sensor.traeger_0123456789ab_lowtemp_count",
        "unique_id": "0123456789ab_lowtemp"
    },
    {
        "config_entry_id": "config_entry_id1",
        "device_id": "device_id1",
        "platform": "traeger",
        "entity_category": "diagnostic",
        "disabled_by": null,
        "entity_id": "sensor.traeger_0123456789ab_state_index_count",
        "unique_id": "0123456789ab_stateIndex"
    },
    {
        "config_entry_id": "config_entry_id1",
        "device_id": "device_id1",
        "platform": "traeger",
        "entity_category": "diagnostic",
        "disabled_by": null,
        "entity_id": "sensor.traeger_0123456789ab_wifi_rssi",
        "unique_id": "0123456789ab_rssi"
    },
    {
        "config_entry_id": "config_entry_id1",
        "device_id": "device_id1",
        "platform": "traeger",
        "entity_category": "diagnostic",
        "disabled_by": null,
        "entity_id": "sensor.traeger_0123456789ab_wifi_ssid",
        "unique_id": "0123456789ab_ssid"
    },
    {
        "config_entry_id": "config_entry_id1",
        "device_id": "device_id1",
        "platform": "traeger",
        "entity_category": null,
        "disabled_by": null,
        "entity_id": "sensor.traeger_0123456789ab_grill_state",
        "unique_id": "0123456789ab_grill_state"
    },
    {
        "config_entry_id": "config_entry_id1",
        "device_id": "device_id1",
        "platform": "traeger",
        "entity_category": null,
        "disabled_by": null,
        "entity_id": "sensor.traeger_0123456789ab_heating_state",
        "unique_id": "0123456789ab_heating_state"
    },
    {
        "config_entry_id": "config_entry_id1",
        "device_id": "device_id1",
        "platform": "traeger",
        "entity_category": null,
        "disabled_by": null,
        "entity_id": "switch.traeger_0123456789ab_smoke",
        "unique_id": "0123456789ab_smoke"
    },
    {
        "config_entry_id": "config_entry_id1",
        "device_id": "device_id1",
        "platform": "traeger",
        "entity_category": null,
        "disabled_by": null,
        "entity_id": "switch.traeger_0123456789ab_keepwarm",
        "unique_id": "0123456789ab_keepwarm"
    },
    {
        "config_entry_id": "config_entry_id1",
        "device_id": "device_id1",
        "platform": "traeger",
        "entity_category": null,
        "disabled_by": null,
        "entity_id": "switch.traeger_0123456789ab_connect",
        "unique_id": "0123456789ab_connect"
    },
    {
        "config_entry_id": "config_entry_id1",
        "device_id": "device_id1",
        "platform": "traeger",
        "entity_category": null,
        "disabled_by": null,
        "entity_id": "number.traeger_0123456789ab_cook_timer",
        "unique_id": "0123456789ab_cook_timer"
    },
    {
        "config_entry_id": "config_entry_id1",
        "device_id": "device_id1",
        "platform": "traeger",
        "entity_category": null,
        "disabled_by": null,
        "entity_id": "number.traeger_0123456789ab_cook_cycle",
        "unique_id": "0123456789ab_cook_cycle"
    },
    {
        "config_entry_id": "config_entry_id1",
        "device_id": "device_id1",
        "platform": "traeger",
        "entity_category": null,
        "disabled_by": null,
        "entity_id": "binary_sensor.traeger_0123456789ab_cook_timer_complete",
        "unique_id": "0123456789ab_cook_timer_complete"
    },
    {
        "config_entry_id": "config_entry_id1",
        "device_id": "device_id1",
        "platform": "traeger",
        "entity_category": null,
        "disabled_by": null,
        "entity_id": "binary_sensor.traeger_0123456789ab_system_timer_complete",
        "unique_id": "0123456789ab_sys_timer_complete"
    },
    {
        "config_entry_id": "config_entry_id1",
        "device_id": "device_id1",
        "platform": "traeger",
        "entity_category": null,
        "disabled_by": null,
        "entity_id": "binary_sensor.traeger_0123456789ab_probe_alarm_fired",
        "unique_id": "0123456789ab_probe_alarm_fired"
    },
    {
        "config_entry_id": "config_entry_id1",
        "device_id": "device_id1",
        "platform": "traeger",
        "entity_category": null,
        "disabled_by": null,
        "entity_id": "climate.0123456789ab_probe_p0",
        "unique_id": "0123456789ab_probe_p0"
    },
    {
        "config_entry_id": "config_entry_id1",
        "device_id": "device_id1",
        "platform": "traeger",
        "entity_category": null,
        "disabled_by": null,
        "entity_id": "sensor.0123456789ab_probe_state_p0",
        "unique_id": "0123456789ab_probe_state_p0"
    },
    {
        "config_entry_id": "config_entry_id1",
        "device_id": "device_id1",
        "platform": "traeger",
        "entity_category": null,
        "disabled_by": null,
        "entity_id": "binary_sensor.0123456789ab_probe_alarm_p0",
        "unique_id": "0123456789ab_probe_alarm_p0"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": null,
        "disabled_by": null,
        "entity_id": "climate.traeger_cd0123456789_climate",
        "unique_id": "cd0123456789_climate"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": null,
        "disabled_by": null,
        "entity_id": "sensor.traeger_cd0123456789_ambient_temperature",
        "unique_id": "cd0123456789_ambient"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": "diagnostic",
        "disabled_by": null,
        "entity_id": "sensor.traeger_cd0123456789_grill_connected",
        "unique_id": "cd0123456789_connected"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": "diagnostic",
        "disabled_by": null,
        "entity_id": "sensor.traeger_cd0123456789_cook_id",
        "unique_id": "cd0123456789_cook_id"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": null,
        "disabled_by": null,
        "entity_id": "sensor.traeger_cd0123456789_cook_timer_end",
        "unique_id": "cd0123456789_cook_timer_end"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": null,
        "disabled_by": null,
        "entity_id": "sensor.traeger_cd0123456789_cook_timer_start",
        "unique_id": "cd0123456789_cook_timer_start"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": "diagnostic",
        "disabled_by": null,
        "entity_id": "sensor.traeger_cd0123456789_current_cycle",
        "unique_id": "cd0123456789_current_cycle"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": "diagnostic",
        "disabled_by": null,
        "entity_id": "sensor.traeger_cd0123456789_current_step",
        "unique_id": "cd0123456789_current_step"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": "diagnostic",
        "disabled_by": null,
        "entity_id": "sensor.traeger_cd0123456789_errors",
        "unique_id": "cd0123456789_errors"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": null,
        "disabled_by": null,
        "entity_id": "sensor.traeger_cd0123456789_pellet_level",
        "unique_id": "cd0123456789_pellet_level"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": "diagnostic",
        "disabled_by": null,
        "entity_id": "sensor.traeger_cd0123456789_server_status",
        "unique_id": "cd0123456789_server_status"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": "diagnostic",
        "disabled_by": null,
        "entity_id": "sensor.traeger_cd0123456789_sys_timer_end",
        "unique_id": "cd0123456789_sys_timer_end"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": "diagnostic",
        "disabled_by": null,
        "entity_id": "sensor.traeger_cd0123456789_sys_timer_start",
        "unique_id": "cd0123456789_sys_timer_start"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": "diagnostic",
        "disabled_by": null,
        "entity_id": "sensor.traeger_cd0123456789_grill_time",
        "unique_id": "cd0123456789_time"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": "diagnostic",
        "disabled_by": null,
        "entity_id": "sensor.traeger_cd0123456789_auger_runtime",
        "unique_id": "cd0123456789_auger"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": "diagnostic",
        "disabled_by": null,
        "entity_id": "sensor.traeger_cd0123456789_fan_runtime",
        "unique_id": "cd0123456789_fan"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": "diagnostic",
        "disabled_by": null,
        "entity_id": "sensor.traeger_cd0123456789_grill_runtime",
        "unique_id": "cd0123456789_runtime"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": "diagnostic",
        "disabled_by": null,
        "entity_id": "sensor.traeger_cd0123456789_hotrod_runtime",
        "unique_id": "cd0123456789_hotrod"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": "diagnostic",
        "disabled_by": null,
        "entity_id": "sensor.traeger_cd0123456789_cook_cycle",
        "unique_id": "cd0123456789_cook_cycles"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": "diagnostic",
        "disabled_by": null,
        "entity_id": "sensor.traeger_cd0123456789_ignite_fail_count",
        "unique_id": "cd0123456789_ignite_fail"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": "diagnostic",
        "disabled_by": null,
        "entity_id": "sensor.traeger_cd0123456789_overheat_count",
        "unique_id": "cd0123456789_overheat"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": "diagnostic",
        "disabled_by": null,
        "entity_id": "sensor.traeger_cd0123456789_lowtemp_count",
        "unique_id": "cd0123456789_lowtemp"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": "diagnostic",
        "disabled_by": null,
        "entity_id": "sensor.traeger_cd0123456789_state_index_count",
        "unique_id": "cd0123456789_stateIndex"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": "diagnostic",
        "disabled_by": null,
        "entity_id": "sensor.traeger_cd0123456789_wifi_rssi",
        "unique_id": "cd0123456789_rssi"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": "diagnostic",
        "disabled_by": null,
        "entity_id": "sensor.traeger_cd0123456789_wifi_ssid",
        "unique_id": "cd0123456789_ssid"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": null,
        "disabled_by": null,
        "entity_id": "sensor.traeger_cd0123456789_grill_state",
        "unique_id": "cd0123456789_grill_state"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": null,
        "disabled_by": null,
        "entity_id": "sensor.traeger_cd0123456789_heating_state",
        "unique_id": "cd0123456789_heating_state"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": null,
        "disabled_by": null,
        "entity_id": "switch.traeger_cd0123456789_smoke",
        "unique_id": "cd0123456789_smoke"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": null,
        "disabled_by": null,
        "entity_id": "switch.traeger_cd0123456789_keepwarm",
        "unique_id": "cd0123456789_keepwarm"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": null,
        "disabled_by": null,
        "entity_id": "switch.traeger_cd0123456789_connect",
        "unique_id": "cd0123456789_connect"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": null,
        "disabled_by": null,
        "entity_id": "number.traeger_cd0123456789_cook_timer",
        "unique_id": "cd0123456789_cook_timer"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": null,
        "disabled_by": null,
        "entity_id": "number.traeger_cd0123456789_cook_cycle",
        "unique_id": "cd0123456789_cook_cycle"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": null,
        "disabled_by": null,
        "entity_id": "binary_sensor.traeger_cd0123456789_cook_timer_complete",
        "unique_id": "cd0123456789_cook_timer_complete"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": null,
        "disabled_by": null,
        "entity_id": "binary_sensor.traeger_cd0123456789_system_timer_complete",
        "unique_id": "cd0123456789_sys_timer_complete"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": null,
        "disabled_by": null,
        "entity_id": "binary_sensor.traeger_cd0123456789_probe_alarm_fired",
        "unique_id": "cd0123456789_probe_alarm_fired"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": null,
        "disabled_by": null,
        "entity_id": "climate.cd0123456789_probe_p0",
        "unique_id": "cd0123456789_probe_p0"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": null,
        "disabled_by": null,
        "entity_id": "climate.cd0123456789_probe_probe0",
        "unique_id": "cd0123456789_probe_probe0"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": null,
        "disabled_by": null,
        "entity_id": "climate.cd0123456789_probe_probe1",
        "unique_id": "cd0123456789_probe_probe1"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": null,
        "disabled_by": null,
        "entity_id": "climate.cd0123456789_probe_12charid1",
        "unique_id": "cd0123456789_probe_12charid1"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": null,
        "disabled_by": null,
        "entity_id": "climate.cd0123456789_probe_12charid2",
        "unique_id": "cd0123456789_probe_12charid2"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": null,
        "disabled_by": null,
        "entity_id": "sensor.cd0123456789_probe_state_p0",
        "unique_id": "cd0123456789_probe_state_p0"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": null,
        "disabled_by": null,
        "entity_id": "sensor.cd0123456789_probe_state_probe0",
        "unique_id": "cd0123456789_probe_state_probe0"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": null,
        "disabled_by": null,
        "entity_id": "sensor.cd0123456789_probe_state_probe1",
        "unique_id": "cd0123456789_probe_state_probe1"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": null,
        "disabled_by": null,
        "entity_id": "sensor.cd0123456789_probe_state_12charid1",
        "unique_id": "cd0123456789_probe_state_12charid1"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": null,
        "disabled_by": null,
        "entity_id": "sensor.cd0123456789_probe_state_12charid2",
        "unique_id": "cd0123456789_probe_state_12charid2"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": null,
        "disabled_by": null,
        "entity_id": "binary_sensor.cd0123456789_probe_alarm_p0",
        "unique_id": "cd0123456789_probe_alarm_p0"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": null,
        "disabled_by": null,
        "entity_id": "binary_sensor.cd0123456789_probe_alarm_probe0",
        "unique_id": "cd0123456789_probe_alarm_probe0"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": null,
        "disabled_by": null,
        "entity_id": "binary_sensor.cd0123456789_probe_alarm_probe1",
        "unique_id": "cd0123456789_probe_alarm_probe1"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": null,
        "disabled_by": null,
        "entity_id": "binary_sensor.cd0123456789_probe_alarm_12charid1",
        "unique_id": "cd0123456789_probe_alarm_12charid1"
    },
    {
        "config_entry_id": "config_entry_id2",
        "device_id": "device_id2",
        "platform": "traeger",
        "entity_category": null,
        "disabled_by": null,
        "entity_id": "binary_sensor.cd0123456789_probe_alarm_12charid2",
        "unique_id": "cd0123456789_probe_alarm_12charid2"
    }
]

const mockDevices = [
    {
        "config_entry_id": "config_entry_id1",
        "id": "device_id1",
        "name": "Johny's Traeger",
    },
    {
        "config_entry_id": "config_entry_id2",
        "id": "device_id2",
        "name": "JohnysOtherOfflineGrill",
    }
]


const mockHass = {
    callWS: vi.fn().mockImplementation((msg) => {
    console.log('Mock callWS called with:', msg);
    if (msg.type === 'config/entity_registry/list') {
        return Promise.resolve(mockEntities);
    } else if (msg.type === 'config/device_registry/list') {
        return Promise.resolve(mockDevices);
    }
    return Promise.resolve({});
    }),
};

describe('TraegerSStrategy', () => {
  it('Generate a Section Strategy All Devices', async () => {
    const config = await TraegerSStrategy.generate({
        type: 'custom:traeger',
        devices: []
    }, mockHass);

    console.log('Generated config cards length: ', config.cards.length);
    expect(config.cards).toHaveLength(14);
    for (let i = 0; i < config.cards.length; ++i) {
      expect(config.cards[i]).toMatchSnapshot();
    }
  });
});

describe('TraegerSStrategy', () => {
  it('Generate a Section Strategy Dev1', async () => {
    const config = await TraegerSStrategy.generate({
        type: 'custom:traeger',
        devices: ['device_id1']
    }, mockHass);

    console.log('Generated config cards length: ', config.cards.length);
    expect(config.cards).toHaveLength(7);
    for (let i = 0; i < config.cards.length; ++i) {
      expect(config.cards[i]).toMatchSnapshot();
    }
  });
});

describe('TraegerSStrategy', () => {
  it('Generate a Section Strategy Dev2', async () => {
    const config = await TraegerSStrategy.generate({
        type: 'custom:traeger',
        devices: ['device_id2']
    }, mockHass);

    console.log('Generated config cards length: ', config.cards.length);
    expect(config.cards).toHaveLength(7);
    for (let i = 0; i < config.cards.length; ++i) {
      expect(config.cards[i]).toMatchSnapshot();
    }
  });
});

describe('TraegerDStrategy', () => {
  it('Generate a Dashboard Strategy All Devices', async () => {
    const config = await TraegerDStrategy.generate({
        type: 'custom:traeger',
        devices: []
    }, mockHass);

    console.log('Generated config views length: ', config.views.length);
    expect(config.views).toHaveLength(2);
    for (let i = 0; i < config.views.length; ++i) {
      expect(config.views[i]).toMatchSnapshot();
    }
  });
});

describe('TraegerDStrategy', () => {
  it('Generate a Dashboard Strategy Dev1', async () => {
    const config = await TraegerDStrategy.generate({
        type: 'custom:traeger',
        devices: ['device_id1']
    }, mockHass);

    console.log('Generated config views length: ', config.views.length);
    expect(config.views).toHaveLength(1);
    for (let i = 0; i < config.views.length; ++i) {
      expect(config.views[i]).toMatchSnapshot();
    }
  });
});

describe('TraegerDStrategy', () => {
  it('Generate a Dashboard Strategy Dev2', async () => {
    const config = await TraegerDStrategy.generate({
        type: 'custom:traeger',
        devices: ['device_id2']
    }, mockHass);

    console.log('Generated config views length: ', config.views.length);
    expect(config.views).toHaveLength(1);
    for (let i = 0; i < config.views.length; ++i) {
      expect(config.views[i]).toMatchSnapshot();
    }
  });
});

describe('TraegerVStrategy', () => {
  it('Generate a View Strategy All', async () => {
    const config = await TraegerVStrategy.generate({
        type: 'custom:traeger-strat',
    }, mockHass);

    console.log('Generated config views length: ', config.cards.length);
    expect(config.cards).toHaveLength(15);
    for (let i = 0; i < config.cards.length; ++i) {
      expect(config.cards[i]).toMatchSnapshot();
    }
  });
});
