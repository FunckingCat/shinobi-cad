# Shinobi · US ANSI + TrackPoint

**Open [SRC/Shinobi.sc](SRC/Shinobi.sc) in SolidCraft.** Clone the repository or download the complete `SRC` folder. Opening the assembly alone loses the links to its parts. No Python or STEP import is needed to edit it.

[Как править модель](docs/SOLIDCRAFT.ru.md) · [Конструкция](docs/DESIGN.ru.md) · [Журнал решений](docs/CONCEPT.ru.md) · [Assembly STEP](exports/step/Shinobi.step)

![SolidCraft assembly](exports/views/assembly.png)

The original TEX Shinobi steel frame, PCB and TrackPoint sit in a one-piece printed chassis between two flat acrylic panels. The removable Bluetooth module sits flush with the lower sheet. Its battery door, power switch and Pair button face the rear. This is a fit prototype, not a factory drawing. Measure the donor before cutting.

## Edit the source, not a derivative

| Source document | Purpose | Guide |
| --- | --- | --- |
| [Chassis](SRC/Case/Chassis.sc) | Printed structure, six seats, guides and ribs | [Parameters](docs/chassis-native.ru.md) |
| [Top](SRC/Case/Top.sc) · [Bottom](SRC/Case/Bottom.sc) | Acrylic panels | [Panel dimensions](docs/panels-native.ru.md) |
| [Frame](SRC/Donor/Frame.sc) | Donor steel, switch positions, stabilizers and mounts | [Frame dimensions](docs/panels-native.ru.md) |
| [Bluetooth](SRC/BLE/Module.sc) | Rear cassette, 11 linked part designs | [Module](docs/ble-native.ru.md) |
| [Keyboard](SRC/Donor/Keyboard.sc) · [Hardware](SRC/Hardware/Fasteners.sc) | Reusable reference solids including PCB, caps, switches and screws | [Parts map](docs/donor-native.ru.md) |

| Chassis | Steel frame |
| --- | --- |
| ![Printed base](exports/views/chassis.png) | ![Steel frame](exports/views/frame.png) |

Save the edited part, run **Update Links** in each parent from the bottom up and save it. Repeated placements share a part. The four mechanical designs and the BLE parts have native histories; the other donor and hardware files contain editable imported solids without the original feature tree. Assembly constraints locate parts, not shared dimensions across independent files.

## Verification and release

SolidCraft CLI and Python 3.12. `make check`, `make build` and `make views` need only the standard library and `solidcraft-cli` on PATH. The independent movement check uses OCCT via CadQuery; it does not generate any parts.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r tools/requirements.txt
make all
```

| Command | Output |
| --- | --- |
| `make check` | Audit links, history, degrees of freedom, shared interfaces and [all-body interference](exports/checks/interference.json) |
| `make build` | [STEP](exports/step/), [DXF in mm](exports/cut/), [3MF](exports/print/), [component BOM](exports/reports/BOM.csv) |
| `make views` | [SolidCraft snapshots](exports/views/) |
| `make motion` | [4 mm key endpoint and sampled BLE travel](exports/checks/motion.json) on the current STEP after `make build` |
| `make snapshot MODEL=SRC/Case/Chassis.sc VIEW=top` | Local `build/preview.png` |

[Print settings](tools/print.json) store the CAD mesh quality and bed-face pick, not a printer or material profile. The BOM counts model occurrences, not items to purchase. `make all` runs the full sequence. None of these commands overwrites `.sc` files.

## Baseline

[`prototype/`](prototype/) preserves the accepted CadQuery study at `df62eda`, including the [original references](prototype/data/references.csv), [key grid](prototype/data/keymap.csv) and archival fit sheets. Its Python sources and images are not the current build. Historical tags `v1` and `v2` predate the monolithic chassis. Independent project, not affiliated with TEX.
