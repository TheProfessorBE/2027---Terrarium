# Control plan: lamps, heating and air

Simplified on 1 January 2027, for a bearded dragon. Nothing has been bought or tested yet.

## In short
- A **KinCony B4** (ESP32-S3) runs everything: schedule, temperatures, limits, LEDs, fan and UVB.
- A **Shelly Pro Dimmer 2PM** dims the two heat sources: channel 1 the basking lamp, channel 2 the ceramic heater.
- The two talk over network cable through a small switch **inside the control box**. They keep working without Wi-Fi, router, internet or Proxmox.
- **Every setpoint can be changed from Home Assistant on Proxmox.** The ESP stores it and does the control itself.
- A separate **over-temperature cut-out** switches off both heat sources without any computer.

## Parts
| Part | For | Status |
|---|---|---|
| [KinCony B4](https://shop.kincony.com/products/esp32-smart-controller-b4-4ch-relay), $ 90 plus shipping | Controller, DIN rail | Chosen |
| Shelly Pro Dimmer 2PM, € 55.99 | Basking lamp and ceramic heater, 200 W per channel | Chosen, see open points |
| Small 5-port network switch | KinCony, Shelly and home network | To find |
| 3 × DS18B20, waterproof, cable of 2 m, plus 2 spare | Basking stone, cool end, warm end | Chosen, see the [shopping list](shopping-list-control.md) |
| MOSFET board, 4 channels with optocouplers, 3 to 20 V in, up to 27 V out | Dimming the LEDs | Chosen, see the [shopping list](shopping-list-control.md) |
| [LEDmegastore 3086](https://ledmegastore.nl/overige/3086-1m-15w-alu-profiel-24v-dc-ip65-waterdicht-met-stekker.html) LED bar, 1 m, 15 W, 24 V: **2 × cold 6000 K and 1 × warm 3000 K**, € 19.17 each | Daylight, 3000 lumens together | Chosen |
| Over-temperature cut-out: a separate terrarium thermostat, set to 35 °C at the cool end | Safety | Already there. Check that it is an on/off type |
| 24 V supply, Mean Well LRS-150-24, 156 W, on a home-made DIN rail adapter | LEDs, 120 W at most | Chosen, see the [shopping list](shopping-list-control.md) |
| 12 V supply, Mean Well HDR-30-12 | KinCony and fan | Chosen, see the [shopping list](shopping-list-control.md) |
| RCBO 30 mA, lockable main switch | Safety | To find |
| Battery for the clock of the KinCony | Right time after a power cut | Check the type on the board |
| Thermometer with its own alarm | Warns when everything else is down | To find |
| AM2302 humidity sensor (wired DHT22) | Humidity, 30 to 40 % | Chosen, see the [shopping list](shopping-list-control.md) |

## What controls what
| Load | Power | Path |
|---|---|---|
| Basking lamp, halogen | 75 W | KinCony → network cable → Shelly channel 1 |
| Ceramic heater | 100 W | KinCony → network cable → Shelly channel 2 |
| UVB | 24 to 39 W | KinCony relay 1. On/off only, never dimmed |
| 2 cold LED bars | 30 W, 1.25 A | IO13 → MOSFET board, channel 1 |
| 1 warm LED bar | 15 W, 0.63 A | IO14 → MOSFET board, channel 2 |
| LED strips behind the walnut | 54 to 75 W, up to 3.1 A | IO21 → MOSFET board, channel 3 |
| Fan, 12 V, 4-pin | about 1 W | IO47, 25 kHz |
| 3 × DS18B20 | | IO48, all three on the same wire |
| AM2302 humidity sensor | | IO17, on its own. It cannot share the wire of the DS18B20 |

Spare: IO40 and relays 2 to 4.

- **Supply:** give the KinCony 12 V. The shop says 12 to 24 V, but the case says 12 V.
- **LEDs:** PWM at **500 Hz**, because the optocouplers switch slowly. A fuse per group. Channel 4 is free, for splitting the strip if channel 3 gets too warm.
- **MOSFET board:** at most 27 V. Measure the 24 V supply before connecting. Check the + and − marks on the outputs on the board itself.
- **Ground:** connect the GND of the KinCony to the input ground of the MOSFET board. The fan shares the 12 V supply with the KinCony.
- **Fan:** IO47 is pulled high on the board, so the fan starts at full speed.
- **Sensors:** use three wires each (3V3, IO48, GND). The pull-up resistor is already on the board.

## Order of the 230 V parts
RCBO → main switch → over-temperature cut-out → Shelly → basking lamp and heater.

The UVB, supplies and controller branch off before the cut-out, so they keep working when it trips.

The lamp and heater draw less than 1 A together. The thermostat may switch them directly if its rating allows 175 W including a halogen lamp. It must be an **on/off** type: a dimming or pulse thermostat must not feed the Shelly.

## Sensors
| Sensor | Place | Used for |
|---|---|---|
| 1 | In a groove in the basking stone | Basking lamp |
| 2 | Cool end, in the shade, 10 cm above the soil | Ceramic heater, fan |
| 3 | Warm end, in the shade | Extra check |

The humidity sensor hangs at the cool end, in the shade. It only measures and warns, it controls nothing.

Every DS18B20 has its own number. Read it before building the sensor in, and label the cable.

The cut-out has its own sensor: at the cool end, in the shade, not in the direct heat of the ceramic heater, and fixed so it cannot fall out of the tank.

## Settings to start with
The ESP only accepts values inside the limits.

| Setpoint | Start | Limits |
|---|---|---|
| Basking stone | 42 °C, held by dimming the lamp | 30 to 45 °C |
| Heater by day, cool end | 22 °C | 15 to 26 °C |
| Heater at night, cool end | 17 °C for a healthy adult, 20 to 22 °C for a young or sick animal | 15 to 24 °C |
| Fan speeds up, cool end | 27 °C | 24 to 30 °C |

| Fixed | |
|---|---|
| Cool end above 29 °C | LED bars to half |
| Cool end above 31 °C | Basking lamp off, message |
| LED bars | 07:30 to 19:30. In the morning the warm bar fades up first, then the cold ones. In the evening the other way round |
| Basking lamp | 07:30 to 19:00 |
| UVB | 08:30 to 18:30 |
| Night | Completely dark |

These are estimates. Correct them after the test week.

## When something fails
| What fails | What happens |
|---|---|
| Wi-Fi, router, internet | Everything keeps working |
| Proxmox or Home Assistant | Everything keeps working with the last setpoints, no graphs or messages |
| Switch in the box, or the KinCony | Shelly turns lamp and heater off within 5 minutes |
| Temperature sensor | The lamp or heater it controls goes off, message |
| Humidity sensor | Message only, nothing goes off |
| Shelly | No lamp **and** no heater. The separate alarm warns |
| Lamp or heater stuck on | The cut-out switches both off when the cool end reaches 35 °C, and on again when it has cooled down. Home Assistant warns when the Shelly disappears |

## Must be set
**Shelly**
- Network cable, fixed IP address in the device itself, cloud off
- After a power cut: **off**, on both channels
- Every command from the ESP carries `toggle_after=300`; the ESP repeats it every 20 seconds
- Auto-off in the Shelly itself: 300 seconds, on both channels. Check that the repeated commands restart this timer: the lamp must stay on for 15 minutes without blinking. If not, turn auto-off off and keep only `toggle_after`
- Plug the network cable in or out only with the power off

**KinCony (ESPHome)**
- Fixed IP address (`manual_ip`), in the same range as the Shelly and outside the DHCP range
- `reboot_timeout: 0s` for the `api`, so it does not restart when Home Assistant is away
- Setpoints as `number` with `min_value`, `max_value` and `restore_value: true`
- Read the clock chip at start-up
- At start-up, first switch all outputs off
- No reading, or exactly 85 °C (the start-up value of a DS18B20), counts as a broken sensor
- All schedules and limits run on the ESP, not in Home Assistant

## Test before the animal moves in
1. Unplug the home network, then switch the whole box off and on. The schedule must carry on and the stone must reach 42 °C.
2. Unplug the KinCony from the switch in the box. Lamp and heater must go off within 5 minutes.
3. Disconnect each sensor in turn. The matching lamp or heater must go off.
4. Warm up the sensor of the cut-out. Both must go off. After cooling down, the Shelly must start with both channels off until the KinCony switches them on again.
   Then run lamp and heater at full power for a few hours, while watching: note the stone temperature and whether the cool end ever reaches 35 °C.
5. Type a setpoint outside the limits in Home Assistant. The ESP must refuse it.
6. Run a full week and log the temperatures. Check the stone with an infrared thermometer.

## Open points
- **Ceramic heater on the Shelly:** Shelly lists bulbs, halogen, LED and transformers, but not heaters. Electrically it is a simple 100 W resistance. Ask Shelly first. If they say no, switch it on and off with relay 2 of the KinCony, still behind the cut-out. That relay does not switch off by itself when the ESP hangs, so then the cut-out is the only backup.
- **Shelly in the box:** it allows at most 40 °C around it. Leave air around it.
- **KinCony relays:** rated 250 V, 7 A. The CE declaration covers radio and interference, not electrical safety. To keep 230 V out of it, let relay 1 switch a small DIN relay for the UVB.
- **KinCony switches on the front:** find out what the four toggle switches do before relying on the relays.
- **MOSFET board:** the seller gives no wiring diagram. Test one board before building it in: 3.3 V on an input, 3 A on the output, 15 minutes at full and at half power. Warm is fine, too hot to touch is not.
- **LED bars:** colour rendering is not stated. Look at the colours over sand and wood before fixing them under the lid.

## Sources
[KinCony B4](https://shop.kincony.com/products/esp32-smart-controller-b4-4ch-relay) · [KinCony B4 pins](https://www.kincony.com/forum/printthread.php?tid=8913) · [ESPHome page for the B4](https://devices.esphome.io/devices/kincony-b4/) · [Shelly specifications](https://kb.shelly.cloud/knowledge-base/shelly-pro-dimmer-2pm) · [Shelly commands](https://shelly-api-docs.shelly.cloud/gen2/ComponentsAndServices/Light)
