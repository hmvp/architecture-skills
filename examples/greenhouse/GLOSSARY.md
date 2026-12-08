# Glossary

- **Greenhouse**: the one building this service keeps the climate of.
- **Zone**: a part of the greenhouse with its own sensors and Actuators, controlled on its own.
- **Grower**: the person who runs the greenhouse, from the panel or at the PLC.
- **Climate reading**: one Zone's air temperature (°C), humidity (%) and soil moisture (%) at one moment, as the sensor gateway sends it.
- **Plausible range**: the values a sensor can really report; a Climate reading outside it is dropped.
- **Setpoint**: the value the service steers a Zone's air temperature, humidity or soil moisture towards.
- **Day schedule**: the Setpoints of a day profile and a night profile, and the times the day and the night start.
- **Setpoint override**: a Setpoint the grower entered for one Zone; it replaces the Day schedule's until the grower clears it.
- **Climate mode**: per Zone, automatic (the service computes the Actuator commands) or manual (the grower's commands go out as given).
- **Manual commands**: the Actuator commands the grower set for a Zone in manual.
- **Actuator**: a heater, a vent or an irrigation valve of a Zone.
- **Actuator command**: heater on or off, vent opening in percent, irrigation valve open or closed.
- **Heating Control, Ventilation Control, Irrigation Control**: the three controllers that compute a Zone's Actuator commands in automatic.
- **Cycle**: one pass over all Zones, every 10 s by default.
- **PLC**: the controller the Actuators hang on; it carries out the Actuator commands.
- **Panel switch**: the switch on the PLC's local panel, per Zone: remote (the PLC follows the service) or local (the grower runs the Actuators by hand).
- **Actuated values**: what the PLC reports it has applied.
- **Alarm**: a condition the grower must know about: frost (air temperature below the frost limit) or sensor silent (no Climate reading for a Zone for some cycles).
- **Acknowledgement**: the grower confirming an alarm has been seen. Planned.

## Avoid

- **target**: say Setpoint.
- **sector**, **compartment**: say Zone.
- **auto**: say automatic, the Climate mode.
