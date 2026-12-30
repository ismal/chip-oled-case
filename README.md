# C.H.I.P. case with a 3.12" OLED screen

A 3D-printed case for the [C.H.I.P. computer](https://en.wikipedia.org/wiki/CHIP_(computer)) (Next Thing Co., v1.0), with a 3.12" SSD1322 OLED screen in front and the USB-A, audio/TV and micro USB (power) ports at the back.

![Case preview](images/preview.png)

> **Status:** designed and checked on the computer, **not printed or tested on a real board yet**. Print the small test piece first.

Closed case: **114.3 x 80.7 x 43.8 mm**. Beside the C.H.I.P. there is about 45 x 50 mm of free space, for example for a battery.

## Parts

| Part | Details |
|---|---|
| Computer | C.H.I.P. v1.0, 41 x 60.5 mm. "v1.0" is printed on the underside |
| Screen | 3.12" OLED, SSD1322, 256 x 64, 16 pins, 100.5 x 33.5 mm board, [this module](https://www.yxmicrodisplay.com/products/3-12-inch-oled-display-module-ssd1322). Set to 4-wire SPI: R19 and R21 fitted, R18 and R20 empty. Other 3.12" modules have different boards |
| Other | Jumper wires, 4 rubber feet, and the screws below |

## Print

| File | How | Material |
|---|---|---|
| `test_chip_holder.stl` | **Print this first** (about 9 cm3). As it opens | any |
| `case_platform.stl` | As it opens, no supports (the USB opening is a 15.5 mm bridge) | PLA or PETG |
| `case_front_panel.stl` | As it opens, face down | PLA or PETG |
| `case_hood.stl` | As it opens, top on the bed | PLA or PETG |
| `chip_clamp.stl` | As it opens, flat, 100 % infill | PLA or PETG |

## Screws

| Where | Screw | Number |
|---|---|---|
| Screen to front panel | M2.5 x 5 pan head, not longer | 4 |
| C.H.I.P. | M2.5 x 5 pan head | 1 |
| Clamp | M2.5 x 5 pan head | 2 |
| Hood, from below | M3 x 10 button head | 4 |

## Assembly

1. C.H.I.P.: sockets up, ports first into the back panel, then lower the front edge. Fit the screw next to the USB-A port.
2. Clamp: lay it on the block, with its two fingers over the edge of the board, and screw it on. The fingers must lie on bare board, not on parts.
3. Screen: screw it to the front panel, picture upright, header on the right seen from the front.
4. Connect the wires, then slide the front panel down into its grooves.
5. Lower the hood and screw it on from below. Stick on rubber feet, so that air can reach the slots in the bottom.

Power button: push a 2 mm stick, not metal, straight down through the front left slot in the top.

## Wiring (3.3 V only)

Wires need a male end for the C.H.I.P. and a female end for the screen. Check each pin against the labels on your own board.

| Screen pin | C.H.I.P. |
|---|---|
| 1 GND, and 7-13 | GND, U14 pin 21 or 22 |
| 2 VDD | VCC-3V3, U14 pin 9 |
| 4 SCLK | CSICK (SPI2_CLK), U14 pin 28 |
| 5 SDIN | CSIHSYNC (SPI2_MOSI), U14 pin 29 |
| 16 CS | CSIPCK (SPI2_CS0), U14 pin 27 |
| 14 D/C | CSID0, U14 pin 31 |
| 15 RST | CSID1, U14 pin 32 |
| 3 and 6 | not connected |

SPI2 must be switched on in Linux with a device tree overlay. D/C and RST are a suggestion; the XIO pins are too slow for D/C.

## Check on your own board

- **Clamp:** its two fingers touch the board at 13 and 21.6 mm from the long edge next to the screw hole. By calculation there is about 0.6 mm to the nearest parts.
- **Jumper wires:** there is 24 mm above the GPIO sockets for plugs and wires.

## Change the design

The case is made by Python scripts in [`source`](source). Install what they need with `pip install manifold3d numpy matplotlib`.

| Script | Does |
|---|---|
| `chip_case.py` | Makes the STL files. All sizes are at the top |
| `check_case.py` | Checks collisions, assembly, plugs and screws with stand-ins for the real parts |
| `render_preview.py` | Draws the preview picture |

## Sources

- C.H.I.P. sizes: the manufacturer's drawing NTC-100088 v1.0 and placement drawings, in [NextThingCo/CHIP-Hardware](https://github.com/NextThingCo/CHIP-Hardware)
- Notes on where the board may be touched: [CHIP, The 9 Dollar Computer](https://www.thingiverse.com/thing:1720526) by SPGilmore. That model itself is not used or included here
- Construction: [music-streamer-case](https://github.com/ismal/music-streamer-case)

## Licence

[MIT](LICENSE): you may use, change, share and sell this design, as long as you keep the copyright notice.
