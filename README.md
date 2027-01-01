# Bearded dragon terrarium

A planted, naturalistic home for a bearded dragon: **130 × 60 × 80 cm**, black betonplex dressed with walnut, sliding glass in front and a fixed window on the side. Every panel comes from two sheets, sawn with a track saw and two hole saws, and goes together with screws, glue and simple tools.

![The terrarium in the evening](docs/images/evening.jpg)

> **Status: designed, not built yet.** Sizes, strength and heat are calculated, not tested. All pictures are renders. They still show a blue-tongue skink, the animal of the first plan. Read [before you order](#before-you-order) first.

**Go straight to:** [Saw plan](build-plan/saw-plan.pdf) · [Build plan](build-plan/build-plan-v5.pdf) · [Build guide](build-plan/build-guide.pdf)

## At a glance

| | |
|---|---|
| Outside, base included | 1300 × 600 × 800 mm |
| Floor inside | 1244 × 554 mm, 0.69 m² |
| Shell | 18 mm black betonplex, two sheets of 2500 × 1250 |
| Inside corners | 27 × 27 mm pine strips, glued and screwed |
| Cladding | Walnut strips 30 × 10 mm on the front and both sides, 45° corners |
| Glass | 6 mm tempered: two sliding panes in front, one fixed pane on the left |
| Side window | 460 × 406 mm opening, square corners |
| Height of the front lip | Glass starts 206 mm above the cabinet |
| Weight | About 65 kg empty, about 220 kg finished |

## How it fits together

![All parts pulled apart](docs/images/parts.jpg)

Pine strips in the inside corners hold the panels together. Almost every screw goes in from the inside, so only the ones in the lid show. The lid comes off for work on the lamps. LED strips behind the back and under the base give the glow. Dimmers and switching go in a separate electrical box beside the tank.

## The side window

![The side window](docs/images/side-window.jpg)

The opening has square corners, in line with the walnut strips. The pane sits behind it and overlaps the opening by 15 mm all round: 490 × 436 mm. Drill the four corners, saw between them, then square them with a sharp chisel.

## Cutting

| Sheet 1 | Sheet 2 |
|---|---|
| ![Sheet 1](docs/images/saw-sheet-1.png) | ![Sheet 2](docs/images/saw-sheet-2.png) |

- The [saw plan](build-plan/saw-plan.pdf) has every cut in order, a drilling page for each panel, and the pine and walnut strips.
- Hole saws: 80 mm for the air holes and the fan, 25 or 26 mm for the cable glands.
- Prefer a CNC shop? The [CNC package](build-plan/terrarium-cnc.zip) has the same parts as DXF files, with [drawings](build-plan/cnc/cnc-drawings.pdf) in English and Dutch.
- **The cut edges come out as bare brown plywood.** Sand them and seal them all, the holes too: primer and two or three thin coats of black paint, or edge sealer.

## Building it

The [build guide](build-plan/build-guide.pdf) has the full text, the shopping list, the lamp positions and the wiring notes.

| | |
|---|---|
| ![Step 1](docs/images/step1.jpg)<br>**1. Bottom and base.** Fix the base pieces and the first strips. | ![Step 2](docs/images/step2.jpg)<br>**2. Back.** Add the upright strips and stand it on the bottom. |
| ![Step 3](docs/images/step3.jpg)<br>**3. Sides.** Walnut first, then the inside strips, then fix both sides. | ![Step 4](docs/images/step4.jpg)<br>**4. Front boards.** The walnut meets at 45° at both corners. |
| ![Step 5](docs/images/step5.jpg)<br>**5. Top frame.** The last strips, flush with the upper edge. | ![Step 6](docs/images/step6.jpg)<br>**6. Glass.** Pond liner, side pane and track. Then measure for the front panes. |
| ![Step 7](docs/images/step7.jpg)<br>**7. Lid and lamps.** Heat plate, lamps and fan. The lid screws on from above. | ![Finished](docs/images/day.jpg)<br>**Done.** Test it empty for a week before the dragon moves in. |

## Light, heat and air

| | |
|---|---|
| Basking | One 75 W halogen spot at the left end, dimmed by an ESP32. Target 42 to 45 °C on the stone |
| Night | One 100 W ceramic heater. By estimate it holds 21 °C in a 15 °C room with the fan slow, but not 24 °C |
| UVB and daylight | 24 W T5 UVB kit and three 15 W LED bars (2 cold, 1 warm), on a day rhythm from the ESP32 |
| Targets | Cool end 25 to 29 °C by day, 17 to 24 °C at night, humidity 30 to 60 %. Based on [ReptiFiles](https://reptifiles.com/bearded-dragon-care/) |
| Floor space | ReptiFiles advises 180 × 60 cm for an adult, and 120 × 60 cm only for a small adult of about 45 cm. This tank has 124 × 55 cm inside |
| Air | In low on the right through three 80 mm holes, out high at the back through an 80 mm fan |
| Safety | A separate over-temperature cut-out switches off both heat lamps, without help from the ESP32 |

Mains wiring is work for an electrician.

## Before you order

1. **Measure the cabinet.** The base needs solid support up to 540 mm from the front edge, and the cabinet must carry about 220 kg.
2. **Measure the board before the first cut.** The parts assume exactly 18.0 mm. If it is more than 0.3 mm off, some sizes must change first.
3. **Order the front glass last.** The sliding track sets its height, and tempered glass cannot be cut afterwards.

## Still open

- **Sliding track for the front glass.** The search brief is in [`glass-track-spec.md`](build-plan/glass-track-spec.md).
- **Lamps, heating, fan and control.** First choices are in the build guide. The search brief is in [`equipment-spec.md`](build-plan/equipment-spec.md). The control design is in [`control-plan.md`](build-plan/control-plan.md), and what to order where is in [`shopping-list-control.md`](build-plan/shopping-list-control.md).

## What is in this repository

| Path | What it is |
|---|---|
| [`build-plan/`](build-plan) | Plan, guide, saw plan, CNC files and the scripts that make them |
| [`model/box5.py`](model/box5.py) | Every size of the current version, with checks for overlaps and screw positions |
| [`model/`](model) | Blender scene: `shell5.py`, `stills5.py` and `film5.py` belong to the current version |
| [`film/`](film) | Scripts that cut the film and make its sound |
| [`DESIGN.md`](DESIGN.md) | Design notes and the reasons behind the choices |

The current version has a **5** in its file names. Files without it, such as `build-plan/betonplex-sheet-1.dxf`, `drawings/` and `page/`, belong to older versions: **do not cut from those**. Films and large renders are not included.

To change a size, edit `model/box5.py` and run it to check. Then run `plan5.py`, `guide5.py`, `saw5.py` and `cnc5.py` in `build-plan/`.
