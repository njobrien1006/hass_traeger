function cooksuggestions(cCycle, devname) {
  return {
    type: "vertical-stack",
    cards: [
      {
        type: "grid",
        square: false,
        columns: 4,
        cards: [
          {
            show_name: true,
            show_icon: true,
            type: "button",
            name: "Step 1",
            icon: "mdi:chef-hat",
            hold_action: {
              action: "none",
            },
            tap_action: {
              action: "call-service",
              service: "number.set_value",
              service_data: {
                value: "1",
              },
              target: {
                entity_id: cCycle,
              },
            },
          },
          {
            show_name: true,
            show_icon: true,
            type: "button",
            name: "Step 0",
            icon: "mdi:cancel",
            hold_action: {
              action: "none",
            },
            tap_action: {
              action: "call-service",
              service: "number.set_value",
              service_data: {
                value: "0",
              },
              target: {
                entity_id: cCycle,
              },
            },
          },
          {
            show_name: true,
            show_icon: true,
            type: "button",
            tap_action: {
              action: "call-service",
              service: "traeger.set_custom_cook",
              data: {
                entity_id: cCycle,
                steps: [],
              },
              target: {},
            },
            name: "Clear Cycle",
            hold_action: {
              action: "none",
            },
            icon: "mdi:cancel",
          },
          {
            show_name: true,
            show_icon: true,
            type: "button",
            tap_action: {
              action: "call-service",
              service: "traeger.set_custom_cook",
              data: {
                entity_id: cCycle,
                steps: [
                  {
                    time_set: 15,
                    set_temp: 225,
                    use_timer: 1,
                  },
                  {
                    time_set: 30,
                    use_timer: 1,
                  },
                  {
                    set_temp: 425,
                    act_temp_adv: 400,
                  },
                  {
                    time_set: 20,
                    use_timer: 1,
                  },
                  {
                    time_set: 20,
                    use_timer: 1,
                  },
                  {
                    shutdown: 1,
                  },
                ],
              },
              target: {},
            },
            name: "Chicken",
            hold_action: {
              action: "none",
            },
            icon: "mdi:food-drumstick",
          },
          {
            show_name: true,
            show_icon: true,
            type: "button",
            tap_action: {
              action: "perform-action",
              data: {
                entity_id: cCycle,
                steps: [
                  {
                    time_set: 15,
                    smoke: 1,
                    set_temp: 180,
                    use_timer: 1,
                  },
                  {
                    probe_set_temp: 210,
                    time_set: 1080,
                    min_delta: 30,
                    max_grill_delta_temp: 225,
                    probe_act_temp_adv: 160,
                  },
                  {
                    min_delta: 35,
                    max_grill_delta_temp: 230,
                    probe_act_temp_adv: 170,
                  },
                  {
                    min_delta: 40,
                    max_grill_delta_temp: 250,
                  },
                  {
                    time_set: 240,
                    set_temp: 210,
                    use_timer: 1,
                  },
                  {
                    shutdown: 1,
                  },
                ],
              },
              target: {},
              perform_action: "traeger.set_custom_cook",
            },
            name: "Pork Butt",
            icon: "mdi:pig",
            hold_action: {
              action: "none",
            },
          },
          {
            show_name: true,
            show_icon: true,
            type: "button",
            tap_action: {
              action: "call-service",
              service: "traeger.set_custom_cook",
              data: {
                entity_id: cCycle,
                steps: [
                  {
                    set_temp: 425,
                    act_temp_adv: 400,
                  },
                  {
                    use_timer: 1,
                    time_set: 5,
                  },
                  {
                    set_temp: 475,
                    use_timer: 1,
                    time_set: 15,
                  },
                  {
                    time_set: 30,
                    use_timer: 1,
                  },
                  {
                    shutdown: 1,
                  },
                ],
              },
              target: {},
            },
            icon: "mdi:pizza",
            name: "Pizza",
            hold_action: {
              action: "none",
            },
          },
          {
            show_name: true,
            show_icon: true,
            type: "button",
            tap_action: {
              action: "call-service",
              service: "traeger.set_custom_cook",
              service_data: {
                entity_id: cCycle,
                steps: [
                  {
                    set_temp: 225,
                    act_temp_adv: 220,
                  },
                  {
                    use_timer: 1,
                    time_set: 15,
                  },
                  {
                    set_temp: 375,
                    use_timer: 1,
                    time_set: 90,
                  },
                ],
              },
            },
            icon: "mdi:pasta",
            name: "F.Lasagna",
            hold_action: {
              action: "none",
            },
          },
          {
            show_name: true,
            show_icon: true,
            type: "button",
            tap_action: {
              action: "call-service",
              service: "traeger.set_custom_cook",
              service_data: {
                entity_id: cCycle,
                steps: [
                  {
                    set_temp: 425,
                    act_temp_adv: 420,
                  },
                  {
                    use_timer: 1,
                    time_set: 5,
                  },
                  {
                    set_temp: 465,
                    act_temp_adv: 460,
                  },
                  {
                    use_timer: 1,
                    time_set: 5,
                  },
                ],
              },
              target: {},
            },
            icon: "mdi:food-steak",
            hold_action: {
              action: "none",
            },
            name: "Steak",
          },
          {
            show_name: true,
            show_icon: true,
            type: "button",
            tap_action: {
              action: "call-service",
              service: "traeger.set_custom_cook",
              service_data: {
                entity_id: cCycle,
                steps: [
                  {
                    set_temp: 200,
                    use_timer: 1,
                    time_set: 20,
                    smoke: 1,
                  },
                  {
                    set_temp: 180,
                    use_timer: 1,
                    time_set: 180,
                  },
                  {
                    set_temp: 190,
                    use_timer: 1,
                    time_set: 30,
                  },
                  {
                    set_temp: 195,
                    use_timer: 1,
                    time_set: 30,
                  },
                  {
                    set_temp: 200,
                    use_timer: 1,
                    time_set: 30,
                  },
                  {
                    set_temp: 205,
                    use_timer: 1,
                    time_set: 20,
                  },
                  {
                    set_temp: 210,
                    use_timer: 1,
                    time_set: 20,
                  },
                  {
                    set_temp: 215,
                    use_timer: 1,
                    time_set: 20,
                  },
                  {
                    set_temp: 220,
                    use_timer: 1,
                    time_set: 20,
                  },
                  {
                    set_temp: 225,
                    use_timer: 1,
                    time_set: 15,
                  },
                  {
                    set_temp: 230,
                    use_timer: 1,
                    time_set: 15,
                  },
                  {
                    set_temp: 235,
                    use_timer: 1,
                    time_set: 15,
                  },
                  {
                    set_temp: 240,
                    use_timer: 1,
                    time_set: 120,
                  },
                  {
                    shutdown: 1,
                  },
                ],
              },
            },
            icon: "mdi:chef-hat",
            name: "P.Ribs",
            hold_action: {
              action: "none",
            },
          },
          {
            show_name: true,
            show_icon: true,
            type: "button",
            tap_action: {
              action: "call-service",
              service: "traeger.set_custom_cook",
              service_data: {
                entity_id: cCycle,
                steps: [
                  {
                    set_temp: 180,
                    smoke: 1,
                    use_timer: 1,
                    time_set: 240,
                  },
                  {
                    set_temp: 200,
                    use_timer: 1,
                    time_set: 30,
                  },
                  {
                    set_temp: 205,
                    use_timer: 1,
                    time_set: 30,
                  },
                  {
                    set_temp: 210,
                    use_timer: 1,
                    time_set: 30,
                  },
                  {
                    set_temp: 215,
                    use_timer: 1,
                    time_set: 30,
                  },
                  {
                    set_temp: 220,
                    use_timer: 1,
                    time_set: 30,
                  },
                  {
                    set_temp: 225,
                    use_timer: 1,
                    time_set: 30,
                  },
                  {
                    set_temp: 230,
                    use_timer: 1,
                    time_set: 120,
                  },
                  {
                    shutdown: 1,
                  },
                ],
              },
            },
            icon: "mdi:chef-hat",
            hold_action: {
              action: "none",
            },
            name: "Roast",
          },
          {
            show_name: true,
            show_icon: true,
            type: "button",
            tap_action: {
              action: "call-service",
              service: "traeger.set_custom_cook",
              data: {
                entity_id: cCycle,
                steps: [],
              },
              target: {},
            },
            name: "Clear Cycle",
            hold_action: {
              action: "none",
            },
            icon: "mdi:cancel",
          },
          {
            show_name: true,
            show_icon: true,
            type: "button",
            tap_action: {
              action: "call-service",
              service: "traeger.set_custom_cook",
              data: {
                entity_id: cCycle,
                steps: [],
              },
              target: {},
            },
            name: "Clear Cycle",
            hold_action: {
              action: "none",
            },
            icon: "mdi:cancel",
          },
        ],
      },
      {
        type: "markdown",
        title: devname + " Cook Cycle Steps",
        content:
          "{% set entity = '" +
          cCycle +
          "'%}" +
          "{% if states[entity] is not none %}" +
          "{% for attr in states[entity].attributes %}" +
          "{% if '_step' in attr %}" +
          "{{ attr }} === {{ state_attr(entity, attr) }}\n\n" +
          "{% endif %}" +
          "{% endfor %}" +
          "{% endif %}",
      },
    ],
  };
}

const SCHEMA = [
  {
    name: "devices",
    selector: {
      device: {
        multiple: true,
        integration: "traeger",
      },
    },
  },
  {
    type: "grid",
    name: "cards",
    column_min_width: "220px",
    schema: [
      {
        name: "Climate",
        default: true,
        selector: { boolean: {} },
      },
      {
        name: "Commands / Sensors",
        default: true,
        selector: { boolean: {} },
      },
      {
        name: "Diag Sensors",
        default: true,
        selector: { boolean: {} },
      },
      {
        name: "MQTT History",
        default: true,
        selector: { boolean: {} },
      },
      {
        name: "Climate History",
        default: true,
        selector: { boolean: {} },
      },
      {
        name: "Timer",
        default: true,
        selector: { boolean: {} },
      },
      {
        name: "HA Cook Cycle",
        default: true,
        selector: { boolean: {} },
      },
      {
        name: "Hist Full Width",
        default: false,
        selector: { boolean: {} },
      },
    ],
  },
];

class TraegerStratEditor extends HTMLElement {
  set hass(hass) {
    this._hass = hass;
    if (this._form) this._form.hass = hass;
  }

  setConfig(config) {
    this._config = { devices: [], ...config };
    this._config = { cards: [], ...config };
    this._render();
  }

  _render() {
    if (!this._form) {
      this._form = document.createElement("ha-form");
      this._form.schema = SCHEMA;
      this._form.computeLabel = (schema) =>
        schema.name === "devices" ? "Devices" : schema.name;

      this._form.addEventListener("value-changed", (ev) => {
        const nextConfig = {
          ...this._config,
          ...ev.detail.value,
        };
        this.dispatchEvent(
          new CustomEvent("config-changed", {
            detail: { config: nextConfig },
            bubbles: true,
            composed: true,
          }),
        );
      });

      this.appendChild(this._form);
    }

    this._form.hass = this._hass;
    this._form.data = this._config;
  }
}

export class TraegerVStrategy {
  static async generate(config, hass) {
    var all_cards = [];
    var climcards = [];
    var notdiagcards = [];
    var diagcards = [];
    var histcards = [];
    var thistcards = [];

    const [tdevices, tentities] = await getTragEntries(hass);

    let traegerentities = [];
    for (let ii = 0; ii < tdevices.length; ++ii) {
      traegerentities = tentities.filter(
        (item) => item.device_id === tdevices[ii].id,
      );

      //Pluck Clim Entities
      for (let i = 0; i < traegerentities.length; ++i) {
        if (
          traegerentities[i].disabled_by === null &&
          traegerentities[i].entity_id.startsWith("climate")
        ) {
          climcards.push({
            type: "thermostat",
            entity: traegerentities[i].entity_id,
          });
        }
      }
      // Push Clim Entities
      if (climcards.length > 0) {
        all_cards.push({
          type: "horizontal-stack",
          cards: climcards,
        });
      }
      //Pluck NonDiag Entities
      for (let i = 0; i < traegerentities.length; ++i) {
        if (
          traegerentities[i].entity_category != "diagnostic" &&
          traegerentities[i].disabled_by === null &&
          !traegerentities[i].entity_id.startsWith("climate")
        ) {
          notdiagcards.push({
            entity: traegerentities[i].entity_id,
          });
        }
      }
      // Push NonDiag Entities
      if (notdiagcards.length > 0) {
        all_cards.push({
          type: "entities",
          entities: notdiagcards,
          title: tdevices[ii].name + " Commands / Sensors",
          show_header_toggle: false,
        });
      }
      //Pluck Diag Entities
      for (let i = 0; i < traegerentities.length; ++i) {
        if (
          traegerentities[i].entity_category === "diagnostic" &&
          traegerentities[i].disabled_by === null
        ) {
          diagcards.push({
            entity: traegerentities[i].entity_id,
          });
        }
      }
      // Push Diag Entities
      if (diagcards.length > 0) {
        all_cards.push({
          type: "entities",
          entities: diagcards,
          title: tdevices[ii].name + " Diag Sensors",
          show_header_toggle: false,
        });
      }
      //Pluck Hist Entities
      for (let i = 0; i < traegerentities.length; ++i) {
        if (
          traegerentities[i].disabled_by === null &&
          (traegerentities[i].unique_id.slice(-10) === "stateIndex" ||
            traegerentities[i].unique_id.slice(-5) === "_time")
        ) {
          histcards.push({
            entity: traegerentities[i].entity_id,
          });
        }
      }
      // Push Hist Entities
      if (histcards.length > 0) {
        all_cards.push({
          type: "history-graph",
          entities: histcards,
          refresh_interval: 0.1,
          title: tdevices[ii].name + " MQTT History",
          hours_to_show: 1,
        });
      }
      //Pluck THist Entities
      for (let i = 0; i < traegerentities.length; ++i) {
        if (
          traegerentities[i].disabled_by === null &&
          (traegerentities[i].unique_id.slice(-8) === "_climate" ||
            traegerentities[i].unique_id.slice(-9) === "_probe_p0" ||
            traegerentities[i].unique_id.slice(-8) === "_ambient" ||
            traegerentities[i].unique_id.slice(-12) === "_grill_state" ||
            traegerentities[i].unique_id.slice(-14) === "_heating_state")
        ) {
          thistcards.push({
            entity: traegerentities[i].entity_id,
          });
        }
      }
      // Push THist Entities
      if (thistcards.length > 0) {
        all_cards.push({
          type: "history-graph",
          entities: thistcards,
          refresh_interval: 0.1,
          title: tdevices[ii].name + " History",
          hours_to_show: 6,
        });
      }
      //Pluck Clock Entities
      for (let i = 0; i < traegerentities.length; ++i) {
        if (
          traegerentities[i].disabled_by === null &&
          traegerentities[i].unique_id.slice(-17) === "_cook_timer_start"
        ) {
          var sTime = traegerentities[i].entity_id;
        }
        if (
          traegerentities[i].disabled_by === null &&
          traegerentities[i].unique_id.slice(-15) === "_cook_timer_end"
        ) {
          var eTime = traegerentities[i].entity_id;
        }
      }
      // Push Clock Entities
      if (sTime != null && eTime != null) {
        all_cards.push({
          type: "custom:timer-clock-card",
          disable_seconds: false,
          start_time: sTime,
          end_time: eTime,
          display_date: "MM/DD/YY HH:mm:ss",
          caption: tdevices[ii].name + "  Timer",
          theme: {
            background: "black",
            hands: "orange",
            numbers: "white",
            border: "grey",
          },
        });
      }

      //Pluck cCycle Entity
      for (let i = 0; i < traegerentities.length; ++i) {
        if (
          traegerentities[i].disabled_by === null &&
          traegerentities[i].unique_id.slice(-11) === "_cook_cycle"
        ) {
          var cCycle = traegerentities[i].entity_id;
        }
      }
      // Push cCycle Entity
      if (cCycle != null) {
        all_cards.push(cooksuggestions(cCycle, tdevices[ii].name));
      }
    }

    all_cards.push({
      type: "custom:traeger-yaml-view",
      context: JSON.stringify({ cards: all_cards }),
    });

    return {
      cards: all_cards,
    };
  }
}

async function getTragEntries(hass) {
  let [entities, devices] = await Promise.all([
    hass.callWS({ type: "config/entity_registry/list" }),
    hass.callWS({ type: "config/device_registry/list" }),
  ]);

  var tentities = entities.filter((item) => item.platform == "traeger");
  tentities = tentities.map(
    ({
      config_entry_id,
      device_id,
      platform,
      entity_category,
      disabled_by,
      entity_id,
      unique_id,
    }) => ({
      config_entry_id,
      device_id,
      platform,
      entity_category,
      disabled_by,
      entity_id,
      unique_id,
    }),
  );
  const uniqueCFG = [...new Set(tentities.map((cfg) => cfg.config_entry_id))];
  var tdevices = devices.filter((item) =>
    uniqueCFG.includes(item.config_entry_id),
  );
  tdevices = tdevices.map(({ config_entry_id, id, name, serial_number }) => ({
    config_entry_id,
    id,
    name,
    serial_number,
  }));
  return [tdevices, tentities];
}

async function buildcards(config, tdevices, tentities, dev, prefix) {
  var all_cards = [];
  var climcards = [];
  var notdiagcards = [];
  var diagcards = [];
  var histcards = [];
  var thistcards = [];
  var traegerentities = [];
  var cards = null;

  console.log("buildcards", config, dev);
  if (Object.hasOwn(config, "cards")) {
    if (config.cards !== null) {
      if (Object.keys(config.cards).length > 0) {
        cards = config.cards;
      }
    }
  }

  for (let ii = 0; ii < tdevices.length; ++ii) {
    if (
      (config.devices == null ||
        Array.isArray(config.devices) & (config.devices.length === 0) ||
        config.devices.includes(tdevices[ii].id)) &
      (dev == "" || tdevices[ii].id == dev)
    ) {
      climcards = [];
      notdiagcards = [];
      diagcards = [];
      histcards = [];
      thistcards = [];
      traegerentities = [];
      traegerentities = tentities.filter(
        (item) => item.device_id == tdevices[ii].id,
      );
      let prefixTXT = "";
      if (prefix) {
        prefixTXT = tdevices[ii].name + " ";
      }

      if (cards === null || (cards["Climate"] ?? true)) {
        //Pluck Clim Entities
        for (let i = 0; i < traegerentities.length; ++i) {
          if (
            traegerentities[i].disabled_by === null &&
            traegerentities[i].entity_id.startsWith("climate")
          ) {
            climcards.push({
              type: "thermostat",
              entity: traegerentities[i].entity_id,
              name: {
                type: "entity",
              },
            });
          }
        }
        // Push Clim Entities
        if (climcards.length > 0) {
          all_cards.push({
            type: "grid",
            square: false,
            cards: climcards,
            title: prefixTXT + "Climate",
            columns: 2,
          });
        }
      }
      if (cards === null || (cards["Commands / Sensors"] ?? true)) {
        //Pluck NonDiag Entities
        for (let i = 0; i < traegerentities.length; ++i) {
          if (
            traegerentities[i].entity_category != "diagnostic" &&
            traegerentities[i].disabled_by === null &&
            !traegerentities[i].entity_id.startsWith("climate")
          ) {
            if (traegerentities[i].entity_id.startsWith("switch")) {
              notdiagcards.push({
                type: "tile",
                entity: traegerentities[i].entity_id,
                name: {
                  type: "entity",
                },
                hide_state: true,
                vertical: false,
                features: [
                  {
                    type: "toggle",
                  },
                ],
                features_position: "inline",
              });
            } else if (
              traegerentities[i].entity_id.startsWith("number")
            ) {
              notdiagcards.push({
                type: "tile",
                entity: traegerentities[i].entity_id,
                name: {
                  type: "entity",
                },
                hide_state: true,
                vertical: false,
                features: [
                  {
                    type: "numeric-input",
                    style: "buttons",
                  },
                ],
                features_position: "inline",
              });
            } else {
              notdiagcards.push({
                type: "tile",
                entity: traegerentities[i].entity_id,
                name: {
                  type: "entity",
                },
              });
            }
          }
        }
        // Push NonDiag Entities
        if (notdiagcards.length > 0) {
          all_cards.push({
            type: "grid",
            square: false,
            cards: notdiagcards,
            title: prefixTXT + "Commands / Sensors",
            columns: 2,
          });
        }
      }
      if (cards === null || (cards["Diag Sensors"] ?? true)) {
        //Pluck Diag Entities
        for (let i = 0; i < traegerentities.length; ++i) {
          if (
            traegerentities[i].entity_category === "diagnostic" &&
            traegerentities[i].disabled_by === null
          ) {
            diagcards.push({
              type: "tile",
              entity: traegerentities[i].entity_id,
              name: {
                type: "entity",
              },
            });
          }
        }
        // Push Diag Entities
        if (diagcards.length > 0) {
          all_cards.push({
            type: "grid",
            square: false,
            cards: diagcards,
            title: prefixTXT + "Diag Sensors",
            columns: 2,
          });
        }
      }
      if (cards === null || (cards["MQTT History"] ?? true)) {
        //Pluck Hist Entities
        for (let i = 0; i < traegerentities.length; ++i) {
          if (
            traegerentities[i].disabled_by === null &&
            (traegerentities[i].unique_id.endsWith("stateIndex") ||
              traegerentities[i].unique_id.endsWith("_time"))
          ) {
            histcards.push({
              entity: traegerentities[i].entity_id,
              name: {
                type: "entity",
              },
            });
          }
        }
        // Push Hist Entities
        if (histcards.length > 0) {
          all_cards.push({
            type: "grid",
            square: false,
            cards: [
              {
                type: "history-graph",
                entities: histcards,
                refresh_interval: 0.1,
                hours_to_show: 2,
              },
            ],
            title: prefixTXT + "MQTT History",
            columns: 1,
            ...(cards !== null &&
              (cards["Hist Full Width"] ?? false) && {
                grid_options: {
                  columns: "full",
                },
              }),
          });
        }
      }
      if (cards === null || (cards["Climate History"] ?? true)) {
        //Pluck THist Entities
        for (let i = 0; i < traegerentities.length; ++i) {
          if (
            traegerentities[i].disabled_by === null &&
            (traegerentities[i].unique_id.endsWith("_climate") ||
              (traegerentities[i].unique_id.includes("_probe_") &&
                traegerentities[i].entity_id.startsWith("climate")) ||
              traegerentities[i].unique_id.endsWith("_ambient") ||
              traegerentities[i].unique_id.endsWith("_grill_state") ||
              traegerentities[i].unique_id.endsWith("_heating_state") ||
              traegerentities[i].unique_id.includes("probe_state"))
          ) {
            thistcards.push({
              entity: traegerentities[i].entity_id,
              name: {
                type: "entity",
              },
            });
          }
        }
        // Push THist Entities
        if (thistcards.length > 0) {
          all_cards.push({
            type: "grid",
            square: false,
            cards: [
              {
                type: "history-graph",
                entities: thistcards,
                refresh_interval: 0.1,
                hours_to_show: 6,
              },
            ],
            title: prefixTXT + "History",
            columns: 1,
            ...(cards !== null &&
              (cards["Hist Full Width"] ?? false) && {
                grid_options: {
                  columns: "full",
                },
              }),
          });
        }
      }
      if (cards === null || (cards["Timer"] ?? true)) {
        //Pluck Clock Entities
        for (let i = 0; i < traegerentities.length; ++i) {
          if (
            traegerentities[i].disabled_by === null &&
            traegerentities[i].unique_id.slice(-17) === "_cook_timer_start"
          ) {
            var sTime = traegerentities[i].entity_id;
          }
          if (
            traegerentities[i].disabled_by === null &&
            traegerentities[i].unique_id.slice(-15) === "_cook_timer_end"
          ) {
            var eTime = traegerentities[i].entity_id;
          }
        }
        // Push Clock Entities
        if (sTime != null && eTime != null) {
          all_cards.push({
            type: "grid",
            square: false,
            cards: [
              {
                type: "custom:timer-clock-card",
                disable_seconds: false,
                start_time: sTime,
                end_time: eTime,
                display_date: "MM/DD/YY HH:mm:ss",
                theme: {
                  background: "black",
                  hands: "orange",
                  numbers: "white",
                  border: "grey",
                },
              },
            ],
            title: prefixTXT + "Timer",
            columns: 1,
          });
        }
      }
      if (cards === null || (cards["HA Cook Cycle"] ?? true)) {
        //Pluck cCycle Entity
        for (let i = 0; i < traegerentities.length; ++i) {
          if (
            traegerentities[i].disabled_by === null &&
            traegerentities[i].unique_id.slice(-11) === "_cook_cycle"
          ) {
            var cCycle = traegerentities[i].entity_id;
          }
        }
        // Push cCycle Entity
        if (cCycle != null) {
          all_cards.push({
            type: "grid",
            square: false,
            cards: [cooksuggestions(cCycle, tdevices[ii].name)],
            title: prefixTXT + "HA Cook Cycle",
            columns: 1,
          });
        }
        //Push Subscription Card
        all_cards.push({
          type: "grid",
          cards: [
            {
              type: "custom:traeger-sub-card",
              grill: tdevices[ii].serial_number,
            },
          ],
          columns: 1,
        });
      }
    }
  }
  return all_cards;
}

export class TraegerSStrategy {
  static getConfigElement() {
    return document.createElement("Traeger-Strat-Editor");
  }

  static getStubConfig(hass) {
    return {
      type: "custom:traeger",
      devices: null,
      cards: {
        Climate: true,
        "HA Cook Cycle": true,
        Timer: true,
        "Climate History": true,
        "Commands / Sensors": true,
        "Diag Sensors": true,
        "MQTT History": true,
        "Hist Full Width": false,
      },
    };
  }

  static async generate(config, hass) {
    const [tdevices, tentities] = await getTragEntries(hass);

    let cards = await buildcards(config, tdevices, tentities, "", true);

    return {
      cards: cards,
    };
  }
}

export class TraegerDStrategy {
  static getConfigElement() {
    return document.createElement("Traeger-Strat-Editor");
  }

  static getCreateSuggestions(hass) {
    return { title: "Traeger Grills", icon: "mdi:grill" };
  }

  static async generate(config, hass) {
    var all_views = [];

    const [tdevices, tentities] = await getTragEntries(hass);

    let cards = {};
    for (let ii = 0; ii < tdevices.length; ++ii) {
      if (
        config.devices == null ||
        Array.isArray(config.devices) & (config.devices.length === 0) ||
        config.devices.includes(tdevices[ii].id)
      ) {
        cards = await buildcards(
          config,
          tdevices,
          tentities,
          tdevices[ii].id,
          false,
        );
        all_views.push({
          title: tdevices[ii].name,
          path: "Grill" + ii,
          cards: [],
          type: "sections",
          max_columns: 4,
          sections: [
            {
              cards: cards,
              column_span: 4,
            },
          ],
        });
      }
    }

    return {
      title: config.title || "Traeger Grills Dashboard",
      views: all_views,
    };
  }
}

customElements.define("traeger-strat-editor", TraegerStratEditor);
customElements.define("ll-strategy-view-traeger-strat", TraegerVStrategy);
customElements.define("ll-strategy-section-traeger", TraegerSStrategy);
customElements.define("ll-strategy-dashboard-traeger", TraegerDStrategy);

window.customStrategies = window.customStrategies || [];
window.customStrategies.push({
  type: "traeger",
  strategyType: "section",
  name: "Traeger Grill Section",
  description: "Traeger Automatic Section View",
});
window.customStrategies.push({
  type: "traeger",
  strategyType: "dashboard",
  name: "Traeger Grill Dashboard",
  description: "Traeger Automatic Dashboard View(s)",
});
