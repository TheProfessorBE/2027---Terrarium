# Shopping list: heat, light, control and sensors

Prices checked on 1 January 2027, before shipping. Nothing has been ordered.

| | Item | Qty | Price | Shop |
|---|---|---|---|---|
| 1 | Basking light: Arcadia Halogen Basking Spot **75 W** | 1 | € 18.99 * | [De Kammieshop](https://www.dekammieshop.nl/en/arcadia-halogen-basing-spot-75w) |
| 2 | Ceramic heater: Arcadia **100 W**, E27 | 1 | € 18.99 * | [De Kammieshop](https://www.dekammieshop.nl/en/arcadia-ceramic-heater-100w) |
| 3 | Controller: **Waveshare ESP32-S3-ETH-8DI-8RO**, SKU 31130. Not "POE", not "-C" | 1 | € 60 to 70 | [Amazon.de](https://www.amazon.de/dp/B0F93T93BL) |
| 4 | Dimmer: Shelly Pro Dimmer 2PM, Wi-Fi and LAN. Choose style **2PM** | 1 | € 55.99 | [Amazon](https://www.amazon.com.be/dp/B0CV843RRW) |
| 5 | Temperature sensors: DS18B20, waterproof, 2 m, brand JOYXYTOP, pack of 5 | 1 pack (2 spare) | € 11.30 | [Amazon](https://www.amazon.com.be/dp/B0HG8Y9X45) |
| 6 | Humidity sensor: DHT22 / AM2302 with cable, brand Andymoro, pack of 3 | 1 pack (2 spare) | € 9.38 | [Amazon](https://www.amazon.com.be/dp/B0HJHDHS2K) |
| 7 | 24 V supply: Mean Well **LRS-150-24**, 156 W. Sold as "KingLed - MeanWell Power Supply LRS-150-24", code 1987 | 1 | € 25.00 | Amazon. Search "KingLed MeanWell LRS-150-24" |
| 8 | LED strip for the glow: COB, 24 V, 2900 K, IP68, 5 m | 1 roll | € 21.01 | [LEDmegastore](https://ledmegastore.nl/waterdichte-enkelkleurige-led-strips-12v-24v/12290-5m-15w-m-cob-led-strip-24v-dc-ip68-240-led-s-per-meter-cob-led-3-jaar-garantie.html) |
| 9 | LED bars for daylight: LEDmegastore 3086, 1 m, 15 W, 24 V. **2 × cold (Koud), 1 × warm (Warm)** | 3 | € 19.17 each, € 57.51 | [LEDmegastore](https://ledmegastore.nl/overige/3086-1m-15w-alu-profiel-24v-dc-ip65-waterdicht-met-stekker.html) |
| 10 | UVB kit: Arcadia ProT5, **12 %**, 24 W, with tube, reflector and ballast | 1 | € 89.98 * | [De Kammieshop](https://www.dekammieshop.nl/arcadia-24w-pro-t5-uvb-kit-12percent-uv-lamp) |
| 11 | 12 V supply: Mean Well **HDR-30-12**, 2 A, DIN rail | 1 | € 17.36 | [Amazon](https://www.amazon.com.be/dp/B071KXJPYB) |
| 12 | MOSFET board for dimming the LEDs: 4 channels, 3 to 20 V in, 3.7 to 27 V out, brand JXRSKJ, pack of 2 | 1 pack | € 16.99 | Amazon, Prime. Search "PWM MOSFET Board 4 Channel JXRSKJ" |
| 13 | Lamp fittings: Arcadia ceramic lamp holder **Pro** with bracket, E27, for items 1 and 2 | 2 | € 24.99 each, € 49.98 * | [De Kammieshop](https://www.dekammieshop.nl/en/arcadia-ceramic-lamp-holder-plus-bracket-pro) |
| 14 | Lamp cages: Arcadia heat lamp cage, 120 × 220 mm, for items 1 and 2 | 2 | € 21.69 each, € 43.38 * | [De Kammieshop](https://www.dekammieshop.nl/arcadia-heat-lamp-cage) |

**Total: about € 496 to 506**, before shipping and import costs.

## Order overview
| Shop | Items | Total |
|---|---|---|
| De Kammieshop | 1, 2, 10, 13, 14 | € 221.32 * |
| Amazon | 3, 4, 5, 6, 7, 11, 12 | about € 196 to 206 |
| LEDmegastore | 8, 9 | € 78.52 |

- **Wait with the Shelly (item 4)** until Shelly confirms that it may run the 100 W ceramic heater. The rest can be ordered.
- **Still to choose:** 5-port network switch, 80 mm 12 V fan with 4-pin plug, RCBO, main switch, and an alarm thermometer or a home-made heat alarm.
- **Home-made or already there:** cable with Dupont connectors, two 4.7 kΩ resistors, DIN rail adapter for the 24 V supply, terrarium thermostat as cut-out.
- **Worth adding:** a spare basking bulb, € 18.99 *.

## Notes
- **Supplies:** the 24 V one feeds only the bars and the strip, 120 W at most. The 12 V one feeds the controller and the fan. The 12 V one can be turned from 10.8 to 13.8 V: set it to 12 V before connecting the controller.
- **24 V supply:** set the 115/230 V switch to **230 V** before the first power-up. It goes on a home-made DIN rail adapter: keep the ventilation holes free, earth the metal case, and cover the 230 V terminals.
- **MOSFET board:** two boards in the pack, one is spare. It takes at most 27 V, so measure the 24 V supply before connecting: it can be turned up to 29 V.
- **LED strip:** the roll covers the back (about 2.5 m) and the base (about 2 m). It can be cut every 5 cm. Seal the cut ends again. The page gives both 12 and 15 W per metre.
- **Prices with a \*:** from an earlier check of De Kammieshop, not rechecked on 1 January 2027.
- **UVB kit:** on/off only, never dim it. Replace the tube every 12 months.
- **Shelly:** ask Shelly about the 100 W ceramic heater before ordering. Do not buy the "Wave" version, that one is Z-Wave.
- **Humidity sensor:** it uses one data wire, but not the same language as the DS18B20. It goes on its own pin, **IO3**. The DS18B20 sensors stay together on IO48.
- **Humidity sensor, place:** cool end, in the shade, away from water and sand. Use 3V3, not 5 V. The cable length is not stated, so it is probably short. Test it with the full cable length first.
- **Temperature sensors:** the chip maker is not stated, so compare all five before building them in: together in ice water (0 °C) and in warm water of about 42 °C. Use the three that agree best. The cable is 2 m: lengthen it outside the tank if needed. Keep the cable away from the lamp and the heater.
