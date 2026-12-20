![Shinobi Clear Case · US ANSI · 92 keys · 717 solids · 2° incline](docs/cover.png)

<p align="center">
  <a href="exports/Shinobi.step"><b>Open STEP</b></a>　·　<a href="exports/parts/">Parts &amp; DXF</a>　·　<a href="exports/Fit-A4.pdf">Print at 1:1</a>　·　<a href="docs/DESIGN.ru.md">На русском</a>
</p>

## Keep the red dot. Lose the plastic shell.

The **TEX Shinobi** has a layout worth keeping. This independent redesign puts its US ANSI key cluster and TrackPoint between two sheets of clear acrylic. One printed chassis sets the typing angle and supports the original steel frame on six integral seats. The three mouse buttons give way to a continuous palm rest.

The rear Bluetooth cassette slides out after removing two stops. Both AA cells and the battery door belong to the cassette. The keyboard itself has no batteries or built-in rechargeable pack. The battery door, power switch and Pair button face the rear. The lower acrylic panel wraps around the cassette, leaving their undersides flush.

> **Digital prototype · physical fit pending.** The 2° incline is a design choice, not a measured factory angle. Before cutting, check the six mounts, long-key stabilizers, USB-C opening and Bluetooth interface against your donor.

![Printed chassis and steel frame with six mounting screws highlighted](docs/layers.png)

## On the workbench

**Fit prototype:** [Inspect the chassis](exports/parts/chassis.step) or [download the STL](exports/parts/chassis.stl). Check the six seats, threads and BLE side slots against the donor before cutting the panels. [Концепция и журнал примерок](docs/CONCEPT.ru.md).

| Component | Design dimensions | Files |
| :--- | :--- | :--- |
| Full assembly | 328 × 255.18 × 37.96 mm | [STEP](exports/Shinobi.step) · [Body index](exports/BOM.csv) |
| Keycaps | 19.05 mm pitch · 16.65 mm mini rows | [STEP](exports/parts/caps.step) · [Coordinates](data/keymap.csv) |
| Steel carrier | 14.05 mm MX openings · 6 mounts | [STEP](exports/parts/01_carrier.step) · [DXF](exports/parts/01_carrier.dxf) |
| PCB mock-up | 284 × 153 mm · mechanical only | [STEP](exports/parts/02_board.step) · [DXF](exports/parts/02_board.dxf) |
| Clear upper panel | 328 × 252 × 3 mm | [STEP](exports/parts/03_acrylic.step) · [DXF](exports/parts/03_acrylic.dxf) |
| Clear lower panel | 328 × 251.85 × 5 mm | [STEP](exports/parts/04_base.step) · [DXF](exports/parts/04_base.dxf) |
| Printed chassis | 328 × 251.85 × 21.05 mm | [STEP](exports/parts/chassis.step) · [STL](exports/parts/chassis.stl) · [Fasteners](exports/parts/fix.step) · [Mounts](exports/mounts.csv) |
| Bluetooth cassette | 214 × 19 × 19.5 mm estimate | [Module](exports/parts/BLE.step) · [Dock](exports/parts/dock.step) · [Rear view](exports/views/rear.png) |

![Rear controls and battery door](exports/views/rear.png)

[Module face](exports/views/ble.png) · [Panel cutout from below](exports/views/notch.png) · [Exploded assembly](exports/views/exploded.png)

![Switch and socket sides of the keyboard](docs/sides.png)

## From a photograph to a switch grid

The small function keys break the standard MX grid. Instead of stretching a single grid across the board, the model uses individual key outlines from the TEX vector layout. A mirrored underside photograph provides a second view of the switch positions.

Fitting **86 shared centers** gave a mean residual of **0.214 mm** and a maximum of **0.734 mm**. Those numbers describe the alignment of the two sources, not machining tolerances.

**Try paper first.** Print [five A3 sheets](exports/Fit-A3.pdf) or [ten tiled A4 sheets](exports/Fit-A4.pdf) at 100%. Check the 100 mm bar, align the crosses, then lay the donor plate over sheet 1. Sheet 5 shows keycap envelopes, not cutouts.

<details>
<summary><b>Geometry checks and their limits</b></summary>

| Check | Result | Record |
|---|---:|---|
| STEP round trip | 717 / 717 solids | [Body index](exports/BOM.csv) |
| Resting position | 0 clashes · 2,288 candidate pairs | [JSON](exports/checks/clash.json) |
| Keys depressed 4 mm | 0 clashes · 856 candidate pairs | [JSON](exports/checks/press.json) |
| Cassette removal, stops off | 0 obstructions in the modeled path | [JSON](exports/checks/slide.json) |

The checks cover the two key positions and a simplified swept volume for the cassette. They do not model spring forces, flex, electrical behavior or wear.

</details>

## Working on the model

Use [AGENTS.md](AGENTS.md) for the source map, coordinate systems and SolidCraft workflow. The assembly path stays the same across Git tags: `v1` is the 99-solid layout study; `v2` is the detailed assembly. Compare with `git diff --stat v1 v2`.

## Rebuild locally

Use Python 3.12 in a virtual environment. The committed [keymap](data/keymap.csv) is sufficient for an offline build after installing dependencies. Generators overwrite the corresponding exports.

```sh
python -m pip install -r requirements.txt
python cad/release.py
python cad/test_chassis.py
python cad/check.py
python cad/check.py press
python cad/test_dock.py
```

With Make, use `make build` for exports and STEP/STL checks, `make check` for geometry tests or `make all` for both plus PDFs and views. Optional SolidCraft CLI: `make inspect` and `make snapshot` write local results to `build/`.

Check `collisions` in `exports/checks/clash.json` and `exports/checks/press.json` and the list in `exports/checks/slide.json`: all should be empty. These tests cover the modeled resting position, the 4 mm endpoint and a simplified removal path, not physical fit or durability. `cad/templates.py` and `cad/render.py` regenerate the PDFs and images; set `SHINOBI_FONT` to a Cyrillic-capable TTF on other platforms.

## Sources

Original TEX photographs and layout artwork are linked in [data/references.csv](data/references.csv), not bundled. Optional `cad/calibrate.py` regenerates the keymap using `data/ANSI.pdf` and `data/front.png` (resize `shi7.png` source proportionally to 1100 × 733, then mirror horizontally). Switch dimensions were cross-checked against [KiSwitch](https://github.com/kiswitch/kiswitch). This project is not affiliated with TEX.
