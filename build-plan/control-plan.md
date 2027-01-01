# Control plan: lamps, heating and air

Decided on 1 January 2027, for a bearded dragon. Nothing has been bought or tested yet.

## In short
- A **Waveshare ESP32-S3-POE-ETH-8DI-8DO** runs everything: schedule, temperatures and limits.
- A **Shelly Pro Dimmer 2PM** dims the two heat sources: channel 1 the basking lamp, channel 2 the ceramic heater.
- The two talk over network cable through a small switch **inside the control box**. They keep working without Wi-Fi, router, internet or Proxmox.
- A separate **over-temperature cut-out** switches off both heat sources without any computer.
- **Home Assistant on Proxmox** only logs, shows graphs and sends messages.

## Parts
| Part | For | Status |
|---|---|---|
| Waveshare ESP32-S3-POE-ETH-8DI-8DO, $ 42.99 | Controller, DIN rail | Chosen |
| Shelly Pro Dimmer 2PM, € 85.90 | Basking lamp and ceramic heater, 200 W per channel | Chosen, see open points |
| Small 5-port network switch | ESP, Shelly and home network | To find |
| PT1000 module, 4 channels, RS485, DIN rail, −40 to 220 °C | Main temperatures | Chosen, questions for the seller |
| 2 × PT1000 probe + 1 spare, 3 to 4 mm thick | Basking stone, cool end | To find |
| 2 × SHT30 probe, RS485, waterproof, loose wires | Humidity and air temperature | Chosen, check supply voltage |
| Finder 38.51.7.024.0050, 24 V DC, plus a spare | UVB on/off | Chosen |
| 3 × TinyTronics 001958 MOSFET module, 5 to 36 V, 15 A | Dimming: cold bars, warm bar, strips behind the walnut | In stock at home |
| LEDmegastore 3086 LED bar, 1 m, 15 W, 24 V, IP65: **2 × cold 6000 K and 1 × warm 3000 K**, € 19.17 each | Daylight, 3000 lumens together | [Chosen](https://ledmegastore.nl/overige/3086-1m-15w-alu-profiel-24v-dc-ip65-waterdicht-met-stekker.html) |
| Over-temperature cut-out with manual reset, and a mechanical contactor | Safety | To find |
| 24 V supply of 150 W, and 12 V for the fan | LED 90 W plus the controls | To find. Mean Well HDR-150-24 is a candidate |
| RCBO 30 mA, lockable main switch | Safety | To find |
| Rechargeable 1220 cell (not a CR1220) | Clock of the controller | To find |
| Thermometer with its own alarm | Warns when everything else is down | To find |

## What controls what
| Load | Power | Path |
|---|---|---|
| Basking lamp, halogen | 75 W | ESP → network cable → Shelly channel 1 |
| Ceramic heater | 100 W | ESP → network cable → Shelly channel 2 |
| UVB | 24 to 39 W | ESP output 1 → 24 V relay. On/off only, never dimmed |
| 2 cold LED bars | 30 W, 1.25 A | PWM on GPIO47 → MOSFET module |
| 1 warm LED bar | 15 W, 0.63 A | PWM on GPIO44 → MOSFET module |
| LED strips behind the walnut | about 45 W | PWM on GPIO1 through the MOSFET module |
| Fan, 12 V, 4-pin | about 1 W | PWM on GPIO48. Must run at full speed without a signal |

- The ESP outputs switch to 0 V: +24 V → relay coil → output. Up to 500 mA each. They are too slow for dimming.
- GPIO47 and GPIO48 are only free without an SD card. If GPIO44 does not reach a connector, put the three bars together on GPIO47.
- PWM at 1 kHz. Every LED group has its own fuse.
- The MOSFET modules switch the minus: connect the minus of the LEDs only to Vout−. Add 10 kΩ between Trig and GND if the module has none, so the LEDs stay off while the ESP starts.

## Order of the 230 V parts
RCBO → main switch → contactor of the cut-out → Shelly → basking lamp and heater.
The UVB, LED supplies and controller branch off before that contactor, so they keep working when it trips.

## Sensors
One RS485 cable, 19200 baud if all modules support it, 120 Ω at both ends, from device to device and not in a star.

| Address | Device | Place |
|---|---|---|
| 1 | PT1000 module, channel 1 | In a groove in the basking stone |
| 1 | PT1000 module, channel 2 | Cool end, in the shade, 10 cm above the soil |
| 1 | PT1000 module, channels 3 and 4 | Room, and spare |
| 2 | SHT30 | Cool end: humidity, and cross-check |
| 3 | SHT30 | Warm end, in the shade |

Set the addresses one device at a time. The sensor of the cut-out is separate: under the top, halfway between the two heat sources, about 54 cm from the left end.

## Settings to start with
| | |
|---|---|
| Basking stone | Held at 42 °C by dimming the lamp |
| Heater by day | On below 22 °C at the cool end |
| Heater at night | On below 17 °C for a healthy adult, 20 to 22 °C for a young or sick animal |
| Cool end above 27 °C | Fan speeds up |
| Above 29 °C | LED bars to half |
| Above 31 °C | Basking lamp off, message |
| LED bars | 07:30 to 19:30. In the morning the warm bar fades up first, then the cold ones. In the evening the other way round |
| Basking lamp | 07:30 to 19:00 |
| UVB | 08:30 to 18:30 |
| Night | Completely dark |

These are estimates. Correct them after the test week.

## When something fails
| What fails | What happens |
|---|---|
| Wi-Fi, router, DHCP, internet | Everything keeps working |
| Proxmox or Home Assistant | Everything keeps working, no graphs or messages |
| Switch in the box, or the ESP | Shelly turns lamp and heater off after 60 seconds |
| Temperature sensor | The lamp or heater it controls goes off, message |
| Shelly | No lamp **and** no heater. The separate alarm warns |
| Lamp or heater stuck on | The cut-out switches both off, reset by hand |

## Must be set
**Shelly**
- Network cable, fixed IP address in the device itself, cloud off
- After a power cut: **off**, on both channels
- Every command from the ESP carries `toggle_after=60`; the ESP repeats it every 20 seconds
- Plug the network cable in or out only with the power off

**ESP (ESPHome)**
- Fixed IP address (`manual_ip`), in the same range as the Shelly and outside the DHCP range
- `reboot_timeout: 0s` for the `api`, so it does not restart when Home Assistant is away
- Read the clock chip at start-up
- At start-up, first switch all outputs off
- All schedules and limits run on the ESP, not in Home Assistant

## Test before the animal moves in
1. Unplug the home network, then switch the whole box off and on. The schedule must carry on and the stone must reach 42 °C.
2. Unplug the ESP from the switch in the box. Lamp and heater must go off within a minute. (Power off first if you unplug the Shelly itself.)
3. Disconnect each sensor in turn. The matching lamp or heater must go off.
4. Warm up the sensor of the cut-out. Both must go off and stay off until the reset.
5. Run a full week and log the temperatures. Check the stone with an infrared thermometer.

## Open points
- **Ceramic heater on the Shelly:** Shelly lists bulbs, halogen, LED and transformers, but not heaters. Electrically it is a simple 100 W resistance. Ask Shelly first. If they say no, use a Finder 38.81.7.024.8240 SSR on ESP output 3.
- **Shelly in the box:** it allows at most 40 °C around it. Leave air around it.
- **Free pins:** check in the Waveshare drawing that GPIO1, 44, 47 and 48 are on a connector.
- **MOSFET modules at 3.3 V:** the shop states 3.3 to 20 V and recommends 5 V or more. Run 2 A for 15 minutes. If the MOSFET gets hot, add a 3.3 to 5 V level shifter.
- **LED bars:** colour rendering is not stated. Look at the colours over sand and wood before fixing them under the lid.
- **PT1000 module:** supply voltage, 2-wire or 3-wire, and the value it gives when a sensor breaks.

## Sources
[Waveshare board](https://www.waveshare.com/esp32-s3-poe-eth-8di-8do.htm) · [Waveshare pins](https://docs.waveshare.com/ESP32-S3-POE-ETH-8DI-8DO) · [Shelly specifications](https://kb.shelly.cloud/knowledge-base/shelly-pro-dimmer-2pm) · [Shelly commands](https://shelly-api-docs.shelly.cloud/gen2/ComponentsAndServices/Light)
