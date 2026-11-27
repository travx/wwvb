# WWVB nightstand transmitter — enclosure (v2)

**v2 fixes the Pi orientation.** v1 put the power/HDMI cutout on the wrong wall. In v2 the Pi sits with its SD card at the RIGHT end (next to the bay); USB/Ethernet exit the LEFT wall, micro-USB power/HDMI/audio exit the BACK wall, and the GPIO header runs along the FRONT next to the rod. The lid is unchanged — reprint only the base.

Two parts, no supports, PLA or PETG, 0.2 mm layers, 3 perimeters, 20 % infill.

| File | Print orientation | Size |
|---|---|---|
| `wwvb_case_base_v2.stl` | as-is (open side up) | 123 × 82 × 31.5 mm |
| `wwvb_case_lid.stl` | as-is (tray side up) | 121 × 80 × 6 mm |
| `wwvb_case.scad` | editable source (OpenSCAD) — every dimension is a named parameter at the top | |

## Layout (looking down into the base, front edge toward you)

```
 ┌──────────────────────────────────────────────────────────┐  back wall: slot for
 │ left wall  ┌───────────────────────────┐   ┌──────┐      │  audio, HDMI, micro-USB
 │ open for   │  Raspberry Pi 2 B / 3 B   │   │DRV   │      │  power
 │ USB / Eth  │  SD card at the RIGHT end │   │8833  │      │
 │            │  GPIO header along front  │   └──────┘      │
 │            └───────────────────────────┘    side bay     │
 │ ─╫──────────═══════ ferrite rod ═══════──────────╫─      │  antenna strip (16 mm)
 └──────────────────────────────────────────────────────────┘
                          finger notch
```

- **Pi**: SD-card end toward the bay (right), micro-USB/HDMI/audio against the back wall, USB/Ethernet through the left-wall opening, GPIO header along the front edge beside the antenna strip. Four M2.5 × 6 mm screws into the standoffs. Header pins 1–9 are at the SD end — the end next to the bay — so the five jumpers are short.
- **Antenna strip** along the front wall: two U-saddles 48 mm apart plus end stops 70 mm apart. Rod in, coil centered, hot glue on the saddles (bare ferrite only). Coil leads run right along the front wall into the bay.
- **Side bay** (right): 22 × 18 mm pad for the DRV8833, foam tape or hot glue.
- **Lid**: unchanged from v1. Watches lie face-up, 12 o'clock against the low rail at the front edge.

## Wiring (same as before)

| DRV8833 | to |
|---|---|
| AIN1 | Pi GPIO 4 (physical pin 7) |
| AIN2 | Pi GND |
| nSLEEP / EEP | Pi 3.3 V (pin 1) |
| VCC / VM | Pi 5 V (pin 2) |
| GND | Pi GND (pin 6) |
| AOUT1, AOUT2 | the two coil wires of the ferrite rod |

Keep the coil leads short and twisted; route them under the Pi board along the front wall. Nothing else goes to the Tufgo module's receiver PCB — only the rod + coil is used.

## Before printing, measure two things

1. **Rod length and diameter.** Default saddles fit up to 70 mm × 12 mm. Set `rod_len` and `rod_d` in the .scad to your rod (+1 mm) and re-export; the saddles and end stops move with it.
2. **DRV8833 board outline.** The 5-pack boards are usually ~20 × 15 mm; the pocket is 22 × 18. Adjust `drv_x`/`drv_y` if yours is a different breakout.

## Using it

Run `txtempus -s WWVB` on the Pi as root (`-v` to see the frames). Set the Pi's clock from NTP first. Put the watches on the lid at bedtime; they will catch the 2–5 AM auto-receive window. A Baby-G stuck on DST will flip from DST to standard time on its first successful sync; press **D** in the morning to confirm the reception time stamp.
