# Shopping list: heat, light, control and sensors

Prices checked on 1 January 2027, before shipping. Nothing has been ordered.

| | Item | Qty | Price | Shop |
|---|---|---|---|---|
| 1 | Basking light: Arcadia Halogen Basking Spot, **choose 75 W** | 1 | € 20.49 | [Pets Place](https://www.petsplace.nl/arcadia-halogen-basking-spot-verwarming-m-844046003836-pps) |
| 2 | Ceramic heater: Arcadia, **choose 100 W**, E27 | 1 | € 20.49 | [Pets Place](https://www.petsplace.nl/arcadia-keramische-warmtelamp-verwarming-m-844046014719-pps) |
| 3 | Controller: KinCony B4 | 1 | $ 90.00 | [KinCony](https://shop.kincony.com/products/esp32-smart-controller-b4-4ch-relay) |
| 4 | Dimmer: Shelly Pro Dimmer 2PM, SPDM-002PE01EU | 1 | € 76.29 | [Zelektro](https://www.zelektro.be/pro-dimmer-2pm-slimme-dubbele-din-rail-dimmer-met-energiemeting-2x200w.html) |
| 5 | Temperature sensors: DS18B20, waterproof, 3 m | 4 (1 spare) | € 5.95 each, € 23.80 | [Elektronica voor jou](https://elektronicavoorjou.nl/product/ds18b20-waterdichte-temperatuur-sensor-3m/) |
| 6 | Humidity sensor: AM2302 (DHT22 in a housing, with wires) | 1 | € 9.95 | [Elektronica voor jou](https://elektronicavoorjou.nl/product/am2302-temperatuur-vochtigheid/) |
| 7 | 24 V supply: Mean Well HDR-150-24, 150 W, DIN rail | 1 | € 33.56 | [Solyd](https://www.solyd.be/nl/mew-meanwell-btt-hdr-150-24-hdr-150-24.html) |
| 8 | LED strip for the glow: COB, 24 V, 3000 K, 10 W/m, IP65, 5 m | 1 roll | € 15.95 | [online-ledshop.be](https://online-ledshop.be/product/cob-led-strip-24v-50w-3000k-5m-ip65/) |
| 9 | LED bars for daylight: LEDmegastore 3086, 1 m, 15 W, 24 V. **2 × cold (Koud), 1 × warm (Warm)** | 3 | € 19.17 each, € 57.51 | [LEDmegastore](https://ledmegastore.nl/overige/3086-1m-15w-alu-profiel-24v-dc-ip65-waterdicht-met-stekker.html) |
| 10 | UVB kit: Arcadia ProT5, **12 %**, 24 W, 57 cm, with tube, reflector and ballast | 1 | € 76.46 | [Reptika](https://reptika.nl/products/arcadia-pro-t5-uvb-kit-12-uv-lamp-24w) |

**Total: € 334.50 plus $ 90.00**, before shipping and import costs.

## Notes
- **24 V supply:** feeds only the bars and the strip, about 90 W. The KinCony and the fan need a separate 12 V supply, which is not on this list yet.
- **LED strip:** the roll covers the back (about 2.5 m) and the base (about 2 m). It can be cut every 3 cm. Seal the cut ends again. The page says "in stock" but also "available from week 32", so check before ordering.
- **UVB kit:** pre-order, about 5 working days. On/off only, never dim it. Replace the tube every 12 months.
- **Shelly:** ask Shelly about the 100 W ceramic heater before ordering. Do not buy the "Wave" version, that one is Z-Wave.
- **Humidity sensor:** it uses one data wire, but not the same language as the DS18B20. It goes on its own terminal, **IO17**. The DS18B20 sensors stay together on IO48.
- **Humidity sensor, place:** cool end, in the shade, away from water and sand. Use 3V3, not 5 V. The cable it comes with is probably short. Test it with the full cable length first.
- **Temperature sensors:** the shop advises at most 100 °C because of the PVC cable. Keep the cable away from the lamp and the heater.
