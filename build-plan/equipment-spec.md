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
| 5 | UVB kit | 1 | T5 HO, 10 to 14 % UVB, with reflector and ballast. 24 W of about 55 cm, and also list 39 W of about 85 cm. On/off only, no dimming needed | Arcadia ProT5 kit 24 W 12 %, € 89.98 |
| 6 | Plant and daylight bar | 1 | LED, about 30 to 40 W, 5500 to 6500 K, high colour rendering, splash-proof, **dimmable**. First choice: 24 V DC, dimmed by PWM. Second: a driver with 0-10 V input | Arcadia Jungle Dawn LED bar 34 W, € 112.49. Find out if it dims, and how |

### Control
The control is designed: see [control-plan.md](control-plan.md). A Waveshare ESP32 controller runs everything and a Shelly Pro Dimmer 2PM dims items 1 and 2. **Do not search for other controllers, dimmers or SSRs.** Only these are still needed:

| # | Item | Qty | Must have |
|---|---|---|---|
| 7 | Network switch | 1 | 5 ports, 100 Mbit/s is enough, supply 24 V or 5 V DC, DIN rail preferred, no fan |
| 8 | PT1000 probes | 3 | Stainless steel, 3 to 4 mm thick, 20 to 30 mm long, waterproof, silicone or PTFE cable of 2 to 3 m, class A or B |
| 9 | Over-temperature cut-out | 1 | Works without the controller: own sensor, **manual reset**, settable somewhere from 45 to 70 °C, opens when its sensor fails if possible. Belimo STB type |
| 10 | Contactor for item 9 | 1 | **Mechanical**, DIN rail, 2 pole, 20 A or more, silent. It cuts the supply ahead of the Shelly |
| 11 | MOSFET dimmer module | 1 | 2 channels or more, 24 V, 5 A per channel, switches on fully with 3.3 V PWM, 1 kHz or higher. Also used for item 19 |
| 12 | Residual-current breaker | 1 | DIN rail, 30 mA, type A, with overcurrent protection (RCBO) |
| 13 | Thermometer with alarm | 1 | Independent of the controller, 2 or more remote sensors, alarm for too hot and too cold. A phone message is a plus |
| 27 | Main switch | 1 | DIN rail, 2 pole, lockable |
| 28 | Rechargeable 1220 cell | 1 | 3 to 3.3 V, **rechargeable**. Not a CR1220 |

### Air
| # | Item | Qty | Must have | Starting point |
|---|---|---|---|---|
| 14 | Fan | 1 | 80 × 80 × 25 mm, 12 V, screw holes 71.5 mm apart, quiet (under 20 dB(A)), made for running non-stop | Noctua NF-A8 PWM |
| 15 | 12 V supply for the fan | 1 | From the 24 V supply or from 230 V, DIN rail preferred. The controller sets the speed by PWM, so item 14 needs a 4-pin plug and must run at full speed without a signal | |
| 16 | Fan grille | 2 | For an 80 mm fan, black, metal | |
| 17 | Round vent grille | 3 | For a hole of 80 mm, black, at most 105 mm outside | |
| 18 | Fine stainless mesh | 1 | About 1 mm openings, enough for four pieces of 120 × 120 mm | |

### Glow behind and below the tank
| # | Item | Qty | Must have |
|---|---|---|---|
| 19 | LED strip | 4.5 m | 24 V, warm white 2700 to 3000 K, about 10 W/m, IP65 or better, high colour rendering, no visible dots |
| 20 | Aluminium profile with milky cover | 4.5 m | Fits item 19, low and narrow |
| 21 | 24 V supply | 1 | DIN rail, at least 120 W if item 6 runs on 24 V, otherwise at least 75 W |
| 22 | (included in item 11) | | |

### Small parts
| # | Item | Qty | Must have |
|---|---|---|---|
| 23 | Cable gland M25 | 2 | Black, thread long enough to pass through an 18 mm board, with nut |
| 24 | Heat-resistant cable | 5 m | Silicone, 3 × 0.75 or 3 × 1 mm², 180 °C, with earth |
| 25 | UV index meter | 1 | Solarmeter 6.5 type. Also find a place that rents or lends one |
| 26 | Smoke alarm | 1 | For the room, EN 14604 |

## Rules
- Only products with a CE mark and a seller in the EU for everything on 230 V. No unbranded mains parts.
- Item 9 must cut power to both items 1 and 2 through the mechanical contactor of item 10, ahead of the Shelly.
- Ask Shelly, or find in its documents, whether the Pro Dimmer 2PM may run a 100 W ceramic heater (a plain resistance). Report the answer and the source.
- Nothing that lights up at night inside the tank.
- Do not guess. Write "not stated" when a specification is missing.

## Report
1. A table with one row per item: product, shop, direct link, price, delivery to Belgium, in stock or not
2. For each item: does it meet every "must have"? yes / no / not stated
3. Real sizes and weights of items 3 to 6 (length, width, height), because they must fit under the lid
4. The maker's minimum distances for items 1, 2 and 5, to the animal and to anything that can burn
5. Total price for the best set and for the cheaper set, and which shops cover the most items in one order
6. A short list of doubts: anything that may not work together, such as a 3.3 V output that is too low for the MOSFET module, or an LED bar that cannot be dimmed

This list supports the design. The electrician checks the final choice of all mains parts.
