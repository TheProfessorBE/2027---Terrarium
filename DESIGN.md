# Bearded dragon terrarium, 1300 x 600 x 800 mm (current version)

This is the version to build. Everything below the line "Older versions" is kept for reference only. Sizes live in `model/box5.py`, which also checks that no parts overlap. `build-plan/plan5.py` and `guide5.py` make the documents, `model/stills5.py` and `film5.py` the pictures and film.

- Animal: bearded dragon since January 2027. The older versions, pictures, film and 3D model were made for a blue-tongue skink. Targets, from ReptiFiles: basking stone 42-45 C, cool end 25-29 C by day, night 17-24 C, humidity 30-60 %, UV index 4-4.5 at about 41 cm from the tube.
- Side window: opening 460 x 406 with square corners, pane 490 x 436 behind it. Corners with a 60 radius were tried and rejected (`WR` in `box5.py`).
- Cutting: by hand, with `build-plan/saw-plan.pdf` (made by `saw5.py`). The CNC files are an alternative.
- CNC files: `build-plan/cnc5.py` writes `build-plan/cnc/` (two nested sheets, one DXF per part, drawings). Zip that folder as `terrarium-cnc.zip` after each change.
- Shell: 18 mm betonplex, no insulation, two sheets of 2500 x 1250. Inside 1244 x 554, floor 0.69 m2.
- Inside corners: 27 x 27 pine strips, glued, screwed and painted black.
- Cladding: walnut strips 30 x 10, four low and four high, on the front and both sides. The front corners are mitred at 45 degrees. The shell stands 10 back there, so the outside stays 1300 x 600.
- Front: two sliding panes 642 wide and 6 thick. The roller track kit sets their height, about 340 to 380 (the model draws 392, for a plain track). Left side: fixed pane. The glass starts 206 above the cabinet; the front board stands 170 high inside.
- Top screws off from above. LED strips glow behind the back and under the bottom.
- No box on top: dimmers and switching go in an electrical box on the side of the cabinet.
- Cabinet: 2000 wide (given). Printer: Bambu Lab H2S (read from the photo), about 492 wide. That leaves about 208 of cabinet top beside the tank and printer together. Cabinet height 830 and depth 500 are still estimates from the photo.
- Heat, room 15 C: 21 C needs about 49 W with the fan off, 77 W on slow. The 100 W heater does not hold 24 C with the fan on slow. All estimates; nothing has been built or tested.

---

# Older versions (superseded, for a blue-tongue skink)

## Blue-tongue skink terrarium, 1240 x 650 x 800 mm

Outside sizes include the light canopy and 20 mm feet. All sizes in mm. Dimensions live in `model/params.py`; `heat.py`, `drawings.py` and `build.py` read them. This document does not update itself.

## Concept
- Black 12 mm betonplex shell, 20 mm insulation between battens, 5 mm PVC-foam liner: 37 mm walls. All betonplex comes from two 2500 x 1250 sheets.
- Front: two sliding panes. Left: one fixed pane, set 12 mm behind the face of the panel. Both 6 mm tempered.
- Hot end left, under one basking bulb. Cool end right, with a rock cave.
- Interior: carved sandstone wall, stacked slabs, red earth, hollow log, deadwood, tussocks.
- Bioactive-ish: drainage layer, living soil, leaf litter, cleanup crew.
- Canopy: open lamp box over the left three quarters, closed dry bay for electronics on the right.

## Why this size
At 1240 long, the lid, floor and back can be cut across the 1250 board, so depth no longer costs a third sheet. Floor inside: 1166 x 576 = 0.67 m2, against 0.58 m2 for 1300 x 550. Depth is fixed at 650: it fits the cabinet top including the battens behind it.

## Placement on the cabinet
Terrarium at the left end, 3D printer at the right end, wall shelf stays.

| | mm | Basis |
|---|---|---|
| Cabinet top to underside of shelf | 1200 | given |
| Free height above the lid | 400 | calculated, enough to lift the loose lid off |
| Cabinet width | about 2000 | estimated from a photo, **measure before cutting** |
| Printer width | 492 | assumed model size, check |
| Gap between terrarium and printer | about 190 | follows from the two rows above |

- Keep that gap open: the air inlet and the electronics vent are both on the terrarium's right side.
- The inlet draws in air from beside the printer. Send printer exhaust and fumes away from it, outdoors if possible, and put the printer on damping feet so vibration does not reach the cabinet top.
- The exhaust fan needs 40-50 free behind the box, so the cabinet has to stand that much further out if the battens end at the wall.

## Limits to know first
- ReptiFiles recommends at least 1.1 m2 of floor for a blue-tongue. This has 0.67 m2, so it is still small by that guide.
- The same guide recommends at least two basking bulbs for even warmth. This uses one wide flood by choice. Check with an IR thermometer that the hot patch is as long as the skink's body.
- Glass on two sides gives less cover. The log and cave matter more, and direct sun must never reach the left pane: it can overheat the tank quickly.
- Nothing here has been built or tested. Heat figures are steady-state estimates.

## Heat balance (estimate)
| Case | Result |
|---|---|
| Hold 21 C at night, room 15 C | 36 W |
| Hold 24 C at night, room 15 C | 54 W |
| Day, all lamps on (124 W), room 20 C, fan off | 41 C mean air |
| Same, fan moving 5 L/s | 30 C |
| Same, fan moving 10 L/s | 27 C |

Estimated real flow through grilles and mesh is 8-9 L/s at full speed, so expect 28-29 C at 20 C in the room and 33-34 C at 25 C.

## Cut list
> **Cut from `build-plan/build-plan-v4.pdf`, not from the sizes below.** It is generated from `build-plan/parts.py`, where every part is checked for fit. Where the two differ, the build plan is right (dry-bay floor and divider, canopy rails, PVC and calcium silicate pieces, batten length).

**Betonplex 12 mm, 2 sheets of 2500 x 1250** (`drawings/cutting-plan.svg`)

| Part | Qty | Size |
|---|---|---|
| Lid | 1 | 1240 x 650 |
| Floor | 1 | 1216 x 638 |
| Back | 1 | 1216 x 756 |
| Right side | 1 | 768 x 650 |
| Left side, with window | 1 | 768 x 650, opening 423 high x 545 wide |
| Front board | 1 | 1216 x 207 |
| Canopy front (set back 8) | 1 | 1216 x 138 |
| Dry-bay floor | 1 | 576 x 283 |
| Dry-bay divider | 1 | 576 x 112 |
| Front posts | 2 | 423 x 25 |

Left window: bottom edge 207 above the panel's lower edge, 45 from its front edge, 60 from its back edge.

**Glass, 6 mm tempered, polished edges**
- Front, sliding: 2 panes, about 603 x 408.
- Left, fixed: 1 pane, 569 x 447. It overlaps the opening by 12 all round, bedded in silicone from the inside and clamped by stops.
- **Order only after the box is built and the tracks are in.** Tempered glass cannot be trimmed.

**Behind the panels**
- PIR 20 mm, about 2.2 m2, below the canopy only.
- Mineral wool 20 mm, about 1.2 m2, around and above the lamps. Never PIR there.
- Pine battens 20 x 30, about 32 m, round every insulation field and behind each fixing point.
- PVC foam board 5 mm, 1 sheet of 2440 x 1220: floor 1166 x 576, back 1166 x 593, right 576 x 593, left low strip 576 x 158, front 1166 x 170, under the dry bay 576 x 283.
- Calcium-silicate board 6 mm, about 0.9 m2, lining the lamp box: walls 112 high, ceiling 883 x 576.
- 64 oak slats, 8 thick, 138 long, about 13 wide. Screw them from behind: glue holds poorly on the film.

## Openings
- Back wall, high on the left: exhaust about 95 x 95 for an 80 mm fan, no backdraft flap: if the fan stops, warm air can still rise out. Run it slowly day and night. Leave at least 40-50 mm of free air between the box and the wall.
- Right side, low: inlet 300 x 60, about 62 above the average soil level.
- Right side, top: dry-bay vent 300 x 52.
- Fine steel mesh inside both habitat openings.

## Equipment

Chosen products, prices and links: page "Lamps, fittings and controls" in `build-plan/build-plan-v4.pdf` (LED is now 34 W, 570 long).
| Item | Position | Control |
|---|---|---|
| 1 x 75 W halogen flood, ceramic socket | 21 cm from the left glass, 388 above the slab | dimmer on a basking-surface probe |
| 1 x 24 W T5 HO UVB, 12 % | behind the bulb, about 440 from the skink's back, no mesh | timer |
| LED bar, about 850 mm, 6500 K, 25 W | front | timer |
| 1 x 100 W ceramic heater | centre, inside a guard | thermostat, night only |
| 80 mm quiet PWM fan | back wall, high left | speed from cool-end air |

Sensors: basking surface, warm-end air, cool-end air, cool-end humidity.

## Setpoints (ReptiFiles)
| | Northern / Eastern | Indonesian types |
|---|---|---|
| Basking surface | 40-46 C | 37-40 C |
| Cool-end air, day | 21-29 C | 24-29 C |
| Night air | 18-24 C | 21-24 C |
| Humidity | 40-60 % | 60-80 % |

UV index at the skink's back: 3-4, set with a meter by changing the slab height. Keep at least 25 cm between skink and tube. Replace the tube yearly.

## Interior
**Rock wall.** Carve 50-80 mm XPS foam into uneven, weathered beds; avoid a regular brick pattern. Glue it to the liner, coat with two or three layers of flexible tile adhesive, then colour with iron-oxide pigments and seal. Keep it thin at soil level so it takes no floor. Leave planting pockets. Nothing foam-based goes under or beside the basking bulb's hot patch.

**Stone.** Use real flat sandstone for basking. Every heavy stone, the cave and the ledge stand on foundation stones resting on the tank floor (on a thin foam mat), never on soil. A digging skink must not be able to undermine them. Fix the slabs together with tile adhesive.

**Ground, bottom to top**
1. 30 mm clay pebbles, with a small standpipe in a front corner to check and siphon water.
2. Root-proof mesh.
3. About 110 mm of soil mix: roughly 40 % peat-free topsoil, 40 % sand, 20 % leaf mould or coir, no fertiliser or perlite. Banked up to the back.
4. 20-40 mm of leaf litter, thickest in the cool half.

**Cleanup crew.** Springtails and a hardy, dry-tolerant isopod. Keep one corner at the cool end lightly damp for them. The skink will eat some, and it makes far more waste than they can process: remove droppings by hand.

**Plants.** Tough tussock grasses and sedges plus a few hardy shrubs, planted behind rocks and wood or in wall pockets, because a blue-tongue flattens what it can reach. Check every species against a reptile-safe plant list, since skinks eat plants. Let plants and crew settle for 4-6 weeks before the skink moves in.

If you choose a Northern, keep the soil surface mostly dry. Constantly wet soil causes skin and breathing problems.

## Build order
1. Have both sheets cut by the shop, including the window. Sand edges and seal every cut edge and screw hole.
2. Screw and glue floor, sides and back into the battens; front board and canopy front last. Check the diagonals.
3. Cut the three openings.
4. Fit the tracks, posts and stops. Measure, order and fit the glass.
5. Fit PIR below the canopy and mineral wool above. Tape the joints.
6. Fit the floor liner, then the walls, with aquarium-grade silicone. Leak-test with 5 cm of water for a day.
7. Line the lamp box so no wood, PIR or wool is exposed.
8. Fix four aluminium rails across the lamp box. All lamps hang from the rails, so the lid lifts free.
9. Fit the dry bay and wiring. Have it checked.
10. Build the rock wall, foundation stones and cave, then add drainage, soil, plants and litter.
11. Run full day and night cycles while the plants settle, until temperatures hold and nothing smells of glue.

Finished weight is roughly 190 kg. Build the interior in place. Stand the box on 15 feet, 5 across by 3 deep, all touching the cabinet top, level the cabinet, and fix cabinet or box to the wall so it cannot tip.

## Electrical safety
- A separate manual-reset temperature limit cuts the basking bulb and ceramic heater, independent of the controller. Start around 45 C at canopy height and adjust during the empty run.
- Software also dims the bulb if the cool end passes 30 C, in case the fan fails.
- 30 mA residual-current protection, correct fuse, earthed rails and guards, heat-resistant wire in the lamp box, drip loop outside.
- A ceramic heater gets hot enough to burn skin and scorch wood. Guard it on all sides.
- Have someone qualified check the mains wiring before first use.

Husbandry figures: ReptiFiles blue-tongue skink care guide (temperature, humidity and light; enclosure size).

## Simple version (proposal, not chosen yet)
Asked for on 30 December 2026, after the 120 x 60 x 80 kit from holzterrarium.de. Script `model/simple.py`, pictures in `renders/simple/`. Build plan v4 is still the detailed version.
- Single skin of 18 mm betonplex, 1240 x 650 x 780, flat on the cabinet. No battens, insulation, feet, lamp box, dry bay, slats or side window.
- Top and bottom 1240 x 650; sides 650 x 744; back 1204 x 744; front strips 1204 x 170 and 1204 x 151; two sliding panes. Fits two sheets.
- 6 mm calcium silicate under the lid above the lamps; liner for the soil; 80 mm fan high in the back; four 80 mm air holes low on the right; electronics outside the tank.
- Estimated heat need, room 15 C: 58 W for 21 C and 86 W for 24 C with the fan off; 83 W and 124 W with the fan slow (4 L/s). Assumes the foam rock wall on back and right.

### Dressed-up simple version (current favourite, plan not made yet)
Script `model/epic.py`, pictures in `renders/epic/`. Same single-skin box, plus:
- Front strips in 18 mm walnut (or walnut-faced) board instead of betonplex; all other cut edges sealed black.
- Left side window again: opening 545 x 423, pane 575 x 453 fixed behind the panel.
- Hidden base, 18 mm offcuts laid flat, 60 in from front and back. Tank is then 798 high.
- Warm LED strips on the back panel and round the base (low voltage).
- Control box 350 x 240 x 100 on top, back right, above the cool side; about 900 to its top. From offcuts, walnut front.
- The owner is an electrician and does the wiring.
- Not checked: strength of the panel joints, floor on the base strips, and whether all devices fit the control box.
