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
| 5 | UVB kit, Arcadia ProT5 12 %, 24 W | 1 | **Chosen**, see [shopping-list-control.md](shopping-list-control.md). Do not search | |
| 6 | Daylight bars | 3 | **Chosen, do not search:** LEDmegastore 3086, 1 m, 15 W, 24 V, IP65, 2 × 6000 K and 1 × 3000 K | [€ 19.17 each](https://ledmegastore.nl/overige/3086-1m-15w-alu-profiel-24v-dc-ip65-waterdicht-met-stekker.html) |

### Control
The control is designed: see [control-plan.md](control-plan.md). A KinCony B4 controller runs everything and a Shelly Pro Dimmer 2PM dims items 1 and 2. **Do not search for other controllers, dimmers, relays or SSRs.** Only these are still needed:

| # | Item | Qty | Must have |
|---|---|---|---|
| 7 | Network switch | 1 | 5 ports, 100 Mbit/s is enough, supply 12 V or 24 V DC, DIN rail preferred, no fan |
| 8 | DS18B20 temperature sensors | 3, plus 1 spare | **Chosen**, see [shopping-list-control.md](shopping-list-control.md). Do not search |
| 9 | Over-temperature cut-out | 1 | Works without the controller: own sensor, **manual reset**, settable somewhere from 45 to 70 °C, opens when its sensor fails if possible. Contact for 230 V that may switch a 75 W halogen lamp and a 100 W heater directly |
| 10 | Contactor | 1 | **Only if item 9 may not switch the lamps directly.** Mechanical, DIN rail, 2 pole, 20 A or more, silent |
| 11 | MOSFET board, 4 channels | 1 pack of 2 | **Chosen**, see [shopping-list-control.md](shopping-list-control.md). Do not search |
| 12 | Residual-current breaker | 1 | DIN rail, 30 mA, type A, with overcurrent protection (RCBO) |
| 13 | Thermometer with alarm | 1 | Independent of the controller, 2 or more remote sensors, alarm for too hot and too cold. A phone message is a plus |
| 27 | Main switch | 1 | DIN rail, 2 pole, lockable |
| 28 | Humidity sensor, AM2302 | 1 | **Chosen**, see [shopping-list-control.md](shopping-list-control.md). Do not search |

### Air
| # | Item | Qty | Must have | Starting point |
|---|---|---|---|---|
| 14 | Fan | 1 | 80 × 80 × 25 mm, 12 V, screw holes 71.5 mm apart, quiet (under 20 dB(A)), made for running non-stop | Noctua NF-A8 PWM |
| 15 | 12 V supply, Snappy 20 W from LEDmegastore | 1 | **Chosen**, see [shopping-list-control.md](shopping-list-control.md). Do not search. Item 14 needs a 4-pin plug and must run at full speed without a signal | |
| 16 | Fan grille | 2 | For an 80 mm fan, black, metal | |
| 17 | Round vent grille | 3 | For a hole of 80 mm, black, at most 105 mm outside | |
| 18 | Fine stainless mesh | 1 | About 1 mm openings, enough for four pieces of 120 × 120 mm | |

### Glow behind and below the tank
| # | Item | Qty | Must have |
|---|---|---|---|
| 19 | LED strip, COB, 24 V, 2900 K, IP68, 10 mm wide | 5 m | **Chosen**, see [shopping-list-control.md](shopping-list-control.md). Do not search |
| 20 | Aluminium profile with milky cover | 4.5 m | Fits item 19, low and narrow |
| 21 | 24 V supply, Mean Well LRS-150-24 | 1 | **Chosen**, see [shopping-list-control.md](shopping-list-control.md). Do not search |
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
- Item 9 must cut power to both items 1 and 2, ahead of the Shelly, directly or through item 10.
- Ask Shelly, or find in its documents, whether the Pro Dimmer 2PM may run a 100 W ceramic heater (a plain resistance). Report the answer and the source.
- Nothing that lights up at night inside the tank.
- Do not guess. Write "not stated" when a specification is missing.

## Report
1. A table with one row per item: product, shop, direct link, price, delivery to Belgium, in stock or not
2. For each item: does it meet every "must have"? yes / no / not stated
3. Real sizes and weights of items 3 to 6 (length, width, height), because they must fit under the lid
4. The maker's minimum distances for items 1, 2 and 5, to the animal and to anything that can burn
5. Total price for the best set and for the cheaper set, and which shops cover the most items in one order
6. A short list of doubts: anything that may not work together, such as a cut-out that may not switch lamps, or a supply that is too small

This list supports the design. The electrician checks the final choice of all mains parts.
