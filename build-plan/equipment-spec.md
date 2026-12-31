# Find: lamps, heating, air and control for a blue-tongue skink terrarium

## Task
Find a buyable product for every item below, with delivery to Belgium. Give 2 options per item where you can: the best fit and a cheaper one. Research only: do not order anything, create accounts or contact sellers.

## The terrarium
- Inside: 1244 mm wide, 554 mm deep, 746 mm high. About 140 mm of that is soil, so roughly 600 mm is free.
- Wooden box (18 mm betonplex) with glass in front and on the left. A 6 mm calcium silicate heat plate sits under the lid, above the heat lamps.
- All lamps hang inside, under the lid. The lid lifts off, so cables need plugs or about 60 cm of slack.
- Room: as cold as 15 °C at night. The tank is sandy, with some humidity.
- Animal: blue-tongue skink, a strong ground lizard. It cannot be allowed to touch a hot lamp.
- Mains is 230 V, 50 Hz. An electrician builds the control box: a separate cabinet with DIN rail, next to the tank.

## Targets
| | |
|---|---|
| Basking stone surface | 40 to 46 °C |
| Cool end by day | 21 to 29 °C |
| Night | 18 to 24 °C |
| UV index at the skink's back | 3 to 4, about 47 cm below the tube |

## Shopping list
The products named here come from an earlier search on dekammieshop.nl on 30 December 2026. Check that they still exist and compare them with others.

### Light and heat
| # | Item | Qty | Must have | Starting point |
|---|---|---|---|---|
| 1 | Basking lamp | 1, plus 1 spare | Halogen flood, 230 V, 75 W, E27, **dimmable**, beam wide enough for a 30 to 40 cm stone at about 42 cm. No LED, no red or blue lamp | Arcadia halogen basking spot 75 W, € 18.99 |
| 2 | Night heater | 1 | Ceramic, no light, 100 W, E27, may be pulsed or dimmed. Also list a 150 W version | Arcadia ceramic heater 100 W, € 18.99 |
| 3 | Lamp fitting with bracket | 2 | **Ceramic** E27, rated for at least 150 W and for ceramic heaters, metal parts can be earthed | Arcadia ceramic lamp holder with bracket, € 24.99 |
| 4 | Lamp cage | 2 | Metal, closed on all sides, about 120 mm wide and 220 mm high or smaller, screws to a flat surface | Arcadia heat lamp cage 120 × 220, € 21.69 |
| 5 | UVB lamp, reflector and ballast | 1 | T5 HO, 24 W, 10 to 14 % UVB, at most 600 mm long. Look for a **dimmable ballast** (DALI or 1-10 V) for one 24 W T5 HO tube, sold separately if needed. Also list the normal kit, which does not dim | Arcadia ProT5 kit 24 W 12 %, € 89.98 (dimming: not stated) |
| 6 | Plant and daylight bar | 1 | LED, about 30 to 40 W, 5500 to 6500 K, high colour rendering, at most 600 mm long, splash-proof, **dimmable**: 24 V with PWM, or a driver with DALI or 1-10 V | Arcadia Jungle Dawn LED bar 34 W, € 112.49. Find out if it dims, and how |

### Control
The owner builds the control: an **ESP32** in the DIN-rail box runs all dimming, schedules and thermostats. Ready-made dimmer and driver modules are welcome when the ESP can steer them. The over-temperature cut-out works entirely without the ESP.

| # | Item | Qty | Must have |
|---|---|---|---|
| 7 | ESP32 controller | 1 | DIN rail or a DIN-rail case, screw terminals, watchdog, runs ESPHome or own firmware. At least 6 free outputs and one 1-Wire bus. Ethernet is a plus |
| 8 | Temperature sensors for the ESP | 4 | Digital (DS18B20 type), sealed in stainless steel, 2 to 3 m cable, up to 100 °C. Places: basking stone, middle, cool end, one spare. Plus 1 sensor for air humidity |
| 9 | Over-temperature cut-out | 1 | **Independent of the ESP**: own sensor, **manual reset**, settable somewhere from 45 to 70 °C, opens when its sensor fails if possible. Belimo STB type |
| 10 | Contactor for item 9 | 1 | **Mechanical**, DIN rail, 230 V coil, 2 pole, 20 A or more. It cuts the supply ahead of the SSR and the dimmer |
| 11 | Real-time clock module | 1 | With battery, so the day rhythm goes on without network |
| 12 | Residual-current breaker | 1 | DIN rail, 30 mA, type A, with overcurrent protection (RCBO) |
| 13 | Thermometer with alarm | 1 | Independent of the ESP, 2 or more remote sensors, alarm for too hot and too cold. A phone message is a plus |
| 27 | Dimmer for the basking lamp | 1 | Phase-angle or trailing-edge, for a 75 W, 230 V halogen, steered by the ESP. First choice: a DIN-rail dimmer with **0-10 V or DALI input**. Second: an isolated dimmer module with **zero-cross detection** and logic input for 3.3 V. Interference filter, works from a load of 75 W |
| 28 | SSR for the ceramic heater | 1, plus 1 spare | **Zero-cross**, 24 to 280 V AC, 10 A or more, DIN rail with heat sink, minimum load current below 0.3 A. Input must switch reliably on 3.3 V, or list a driver stage with it |
| 29 | Fuse or breaker for items 27 and 28 | 2 | As the makers prescribe |
| 30 | Isolating switch | 1 | DIN rail, 2 pole, lockable. An SSR leaks a little current and never isolates |
| 31 | Interface from the ESP to the drivers and dimmer | 1 set | 0-10 V outputs (or a DALI interface) for items 5, 6 and 27, isolated from the mains |
| 32 | 5 V supply for the ESP | 1 | DIN rail, 230 V in, SELV output, at least 10 W |

### Air
| # | Item | Qty | Must have | Starting point |
|---|---|---|---|---|
| 14 | Fan | 1 | 80 × 80 × 25 mm, 12 V, screw holes 71.5 mm apart, quiet (under 20 dB(A)), made for running non-stop | Noctua NF-A8 PWM |
| 15 | Fan control and 12 V supply | 1 each | The ESP sets the speed: 4-pin PWM fan (25 kHz) with speed signal, so the ESP notices a stopped fan. If the ESP fails, the fan must keep running. DIN-rail supply preferred | |
| 16 | Fan grille | 2 | For an 80 mm fan, black, metal | |
| 17 | Round vent grille | 3 | For a hole of 80 mm, black, at most 105 mm outside | |
| 18 | Fine stainless mesh | 1 | About 1 mm openings, enough for four pieces of 120 × 120 mm | |

### Glow behind and below the tank
| # | Item | Qty | Must have |
|---|---|---|---|
| 19 | LED strip | 4.5 m | 24 V, warm white 2700 to 3000 K, about 10 W/m, IP65 or better, high colour rendering, no visible dots |
| 20 | Aluminium profile with milky cover | 4.5 m | Fits item 19, low and narrow |
| 21 | 24 V supply | 1 | At least 60 W, DIN rail preferred |
| 22 | Dimmer for item 19 | 1 | 24 V MOSFET module, input for 3.3 V PWM from the ESP, 3 A or more, flicker-free at 1 kHz or higher |

### Small parts
| # | Item | Qty | Must have |
|---|---|---|---|
| 23 | Cable gland M25 | 2 | Black, thread long enough to pass through an 18 mm board, with nut |
| 24 | Heat-resistant cable | 5 m | Silicone, 3 × 0.75 or 3 × 1 mm², 180 °C, with earth |
| 25 | UV index meter | 1 | Solarmeter 6.5 type. Also find a place that rents or lends one |
| 26 | Smoke alarm | 1 | For the room, EN 14604 |

## Rules
- Only products with a CE mark and a seller in the EU for everything on 230 V. No unbranded mains parts.
- Every lamp must be dimmable, but each in its own way:

| Item | How to dim it | Not like this |
|---|---|---|
| 1 Basking halogen | Phase-angle or trailing-edge dimming (item 27) | A zero-cross SSR: it makes the lamp flicker |
| 2 Ceramic heater | Slow pulses from the ESP through a zero-cross SSR (item 28), a few seconds each | Fast PWM |
| 5 UVB tube | Only through a dimmable ballast | An SSR or wall dimmer ahead of the ballast |
| 6 and 19 LED | Through the driver: DALI, 1-10 V or PWM | An SSR or wall dimmer ahead of the driver |

- In daily use the UVB tube runs at full power, because dimming also lowers the UV. Its distance sets the UV index. Dimming is only for start and end of the day.
- Item 9 must cut power to both items 1 and 2 through the mechanical contactor of item 10. An SSR that fails usually stays **on**, so no SSR may be the safety switch.
- When the ESP starts, restarts or hangs, items 27 and 28 must be **off**. Check for each module what its output does without a signal.
- Every mains module needs clear isolation between 230 V and the control side, stated in its data sheet. No bare hobby boards without a CE mark or data sheet.
- Nothing that lights up at night inside the tank.
- Do not guess. Write "not stated" when a specification is missing.

## Report
1. A table with one row per item: product, shop, direct link, price, delivery to Belgium, in stock or not
2. For each item: does it meet every "must have"? yes / no / not stated
3. Real sizes and weights of items 3 to 6 (length, width, height), because they must fit under the lid
4. The maker's minimum distances for items 1, 2 and 5, to the animal and to anything that can burn
5. Total price for the best set and for the cheaper set, and which shops cover the most items in one order
6. A short list of doubts: anything that may not work together, such as a 3.3 V output that is too low for the SSR or dimmer, or a lamp below the minimum load

This list supports the design. The electrician checks the final choice of all mains parts.
