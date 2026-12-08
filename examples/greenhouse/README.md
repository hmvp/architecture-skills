# Greenhouse climate service

A sample service: it keeps the climate of one greenhouse's Zones at their
Setpoints. Every cycle (10 s by default) it takes the latest Climate reading of
each Zone from the sensor gateway, computes the Actuator commands (heater,
vent opening, irrigation valve) and sends them to the PLC. The grower steers
it from a panel over an HTTP JSON API. The domain words are in
[GLOSSARY.md](GLOSSARY.md).

Python 3.11 or later, standard library only.

## Run

    cd examples/greenhouse
    python3 -m greenhouse            # the service
    python3 -m greenhouse simulate   # against an in-process plant model; prints the last state
    python3 -m greenhouse spec       # the interface description, as JSON

`simulate --cycles N` runs N cycles of simulated time as fast as it can;
`--http` also serves the API on a free port.

## Tests

From the repository root:

    python3 -m unittest discover -s examples/greenhouse/tests -t examples/greenhouse

## Settings

Read once at start from the environment, `GREENHOUSE_<NAME>`:

| Name | Default | |
|---|---|---|
| `ZONES` | `north,south,propagation` | the Zones |
| `CYCLE_S` | `10` | seconds between cycles |
| `GATEWAY_PORT` | `5005` | UDP port the sensor gateway sends readings to |
| `PLC_HOST`, `PLC_PORT` | `127.0.0.1`, `5006` | where the Actuator commands go |
| `HTTP_PORT` | `8080` | the API |
| `STATE_FILE` | `greenhouse-state.json` | Climate modes and Setpoint overrides |
| `ALARM_URL` | empty: alarms are only logged | the panel's alarm endpoint |
| `DAY_START`, `NIGHT_START` | `06:00`, `20:00` | the Day schedule |
| `DAY_PROFILE`, `NIGHT_PROFILE` | `air_temp=22,humidity=70,soil_moisture=40`, `air_temp=17,humidity=80,soil_moisture=40` | Setpoints per period |
| `SILENT_CYCLES` | `3` | cycles without a reading before the sensor silent alarm |
| `FROST_C` | `2.0` | the frost alarm's limit |

## Interfaces

`python3 -m greenhouse spec` prints all of them with their fields.

- **Sensor gateway → service**, UDP JSON on `GATEWAY_PORT`, one datagram per
  Zone: `{"zone", "air_temp", "humidity", "soil_moisture"}`. A reading outside
  the plausible range is dropped.
- **Service → PLC**, UDP JSON, one datagram per Zone and cycle:
  `{"zone", "seq", "heater", "vent", "valve"}`. The PLC answers each with the
  actuated values and its panel switch: `{"zone", "heater", "vent", "valve",
  "switch": "remote" | "local"}`. On `local` the PLC ignores our commands.
- **Service → panel**, HTTP POST of each alarm raised or cleared to `ALARM_URL`.
- **Panel → service**, HTTP JSON:

| | |
|---|---|
| `GET /state` | per Zone: Climate mode, Setpoints, the reading used, commands, actuated values, panel switch |
| `PUT /zones/{zone}/mode` | `{"mode": "automatic" \| "manual"}` |
| `PUT /zones/{zone}/override` | `{"air_temp": 24}`, any of the three; refused outside the limits |
| `DELETE /zones/{zone}/override[/{quantity}]` | back to the Day schedule |
| `PUT /zones/{zone}/manual` | `{"heater", "vent", "valve"}`, only in manual |
| `POST /alarms/{id}/ack` | planned, answers 501 |

## Planned

- **Acknowledging alarms.** The grower should be able to acknowledge an alarm
  from the panel, so it is not sent again and the panel can show who has seen
  it. The endpoint and the `acknowledged` field exist; nothing sets it yet.
