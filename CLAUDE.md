# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A hardware project, not a software application: a Raspberry Pi 2B runs the third-party
[hzeller/txtempus](https://github.com/hzeller/txtempus) binary to emit the WWVB 60 kHz time code on
GPIO 4, a DRV8833 H-bridge drives a ferrite-rod coil, and radio-controlled Casio watches sync from the
lid of a 3D-printed case. `README.md` is the source of truth for the BOM, wiring table, Pi imaging
steps and usage; `case/CASE_README.md` covers print settings and assembly.

There is no build system, test suite, linter or dependency manifest. The repo holds documentation,
generated artifacts (STLs, PNGs), and the scripts that generated them.

## Commands

Case geometry (OpenSCAD is the canonical source):

```
openscad -o case/wwvb_case_base_v2.stl case/wwvb_case.scad
```

That exports whichever part is uncommented in the `RENDER` block at the bottom of
`case/wwvb_case.scad` (`base()` by default). To export the lid, switch the block to `lid();` and
write to `case/wwvb_case_lid.stl`.

Python generators (need `trimesh`, `manifold3d`, `numpy`; the diagram scripts need `playwright` with
Chromium installed):

```
python3 tools/build_case_stl.py     # base STL without OpenSCAD
python3 tools/draw_wiring.py        # wiring diagram PNG
python3 tools/draw_layout.py        # case layout PNG
```

These scripts were written in a sandbox and will not run as-is here — see "Generator scripts" below.

On the Pi (`ssh travis@wwvb.local`, key auth; 192.168.4.64 as of November 2026. Raspberry Pi OS Lite
32-bit; sudo needs a password, so root steps must be run by the user. If the name stops resolving,
check whether Avahi renamed itself to `wwvb-2.local` — see the note in `pi/setup.sh`):

```
bash setup.sh                                    # one-time: builds txtempus, installs + starts wwvb.service
~/txtempus/build/txtempus -s WWVB -n -v -r 1     # dry run, no root or GPIO: prints one frame
python3 ~/keying-check.py                        # no root: compares live GPIO 4 keying with the expected frame
sudo ~/txtempus/build/txtempus -s WWVB -v      # manual run, prints each one-minute frame
systemctl status wwvb
```

## Things that span multiple files

### Case dimensions are duplicated three times

The same parameters (wall, margins, `ant_zone`, `bay_w`, Pi board and hole pattern, rod and saddle
sizes, DRV8833 pocket, connector offsets) are hard-coded independently in:

- `case/wwvb_case.scad` — parametric source, has both `base()` and `lid()`
- `tools/build_case_stl.py` — a manifold3d port of `base()` only; there is no Python lid
- `tools/draw_layout.py` — the to-scale top-down diagram (some values, like the 85 × 56 Pi outline and
  standoff offsets, are inlined as literals rather than named)

A geometry change has to be made in all three, then both the STL and `diagrams/case_layout_v2.png`
regenerated, and the dimension callouts in `README.md` and `case/CASE_README.md` (123 × 82 × 31.5 mm,
70 × 12 mm rod, 22 × 18 mm pad) updated to match.

### Coordinate convention and the v2 orientation

Origin is the front-left outside corner of the base; +x runs right, +y runs toward the back wall,
+z up. The antenna strip occupies the first `ant_zone` mm behind the front wall, the Pi sits behind
it, and the DRV8833 bay is at the right end.

The Pi is mounted with the **SD card at the right end**, so every Pi feature measured "from the SD
end" is computed as `pi_ox + pi_x - offset` (standoffs, the back-wall connector slot). This is the
whole point of v2: a Pi's micro-USB and GPIO header are on opposite long edges, and v1 put the power
cutout on the wrong wall. `case/wwvb_case_base_v1_superseded.stl` is kept for reference only — don't
regenerate or "fix" it. The lid did not change between v1 and v2.

### Wiring appears in four places

The five-jumper pinout (header pins 1/2/6/7/9 → nSLEEP/VCC/GND/AIN1/AIN2) is stated in `README.md`,
`case/CASE_README.md`, `tools/draw_wiring.py` (the `hi` dict, `drv_left`, `wire(...)` calls and
`legend_rows`), and the pin-dot positions in `tools/draw_layout.py`. GPIO 4 is txtempus's output
pin, so it is not a free choice.

### Generator scripts

All three scripts in `tools/` carry leftovers from the environment they were written in:

- Output paths are absolute `/mnt/user-data/outputs/...`, and the filenames differ from what is
  checked in (`WWVB_Wiring_Pi2B.png` → `diagrams/wiring_pi2b.png`, `WWVB_Case_Layout_v2.png` →
  `diagrams/case_layout_v2.png`, base STL → `case/`). Fix the path before running.
- The diagram scripts build an SVG as one large f-string, write scratch `wiring.svg` / `wiring.html` /
  `layout.html` into the current directory, and screenshot them with headless Chromium at 2× scale.
- They run top-to-bottom at import with no `main()` or arguments.

### Pi service

txtempus is **patched** (`pi/txtempus-ook.patch`, applied by `setup.sh`): stock txtempus signals
WWVB bits by attenuating through a resistor divider on GPIO 17, which this build does not have, so
unpatched it sends a bare carrier. The patch makes `CarrierPower::LOW` switch the carrier off and
makes "off" drive GPIO 4 low instead of floating it. Don't rebuild from a fresh upstream clone
without it. The patch was generated against upstream master as fetched in November 2026 and touches only
`src/rpi-control.cc`.

Confirmed end to end on 2026-11-27: a radio-controlled watch in manual receive synced from the lid
with the patched, on-off-keyed build, so the keying approach works with real receivers.

GPIO 4 must never sit high or floating while txtempus is not running: with AIN2 tied low, AIN1 high
puts steady DC through the 0.1 mm coil wire. `setup.sh` adds `gpio=4=op,dl` to
`/boot/firmware/config.txt` for that reason. `pi/coil-test.sh` uses this deliberately, in 1 s
pulses, as a no-root wiring check (`pinctrl` works for the `gpio` group; txtempus itself needs root).

`pi/wwvb.service` hard-codes `/home/travis/txtempus/build/txtempus` (upstream builds with CMake into `build/`); `pi/setup.sh` rewrites that prefix to
`$HOME` with `sed` when installing, and expects `wwvb.service` and `txtempus-ook.patch` in the home directory next to it.
The unit orders itself after `time-sync.target` because the Pi 2 has no RTC — transmitting before NTP
sync would broadcast the wrong time to the watches.

### The Pi's SD card may be read-only

The box is powered by plugging and unplugging, so the README's "Read-only SD card" step puts an
overlay on the root filesystem. Before changing anything on the Pi, check
`grep -c overlayroot=tmpfs /proc/cmdline`: if it prints 1, writes (including `scp` into the home
directory and `apt`) land in RAM and are gone at the next power cycle. Persistent changes need
`sudo raspi-config nonint disable_overlayfs`, a reboot, the change, then re-enabling. `setup.sh`
must be run with the overlay off.

## Constraints worth knowing before suggesting changes

- txtempus supports Pi 1–4, not Pi 5; the Pi 2 is ARMv7, hence the 32-bit OS.
- The coil is driven directly by the H-bridge with no tuning capacitor or series resistor, and the
  README's legal note (FCC Part 15.209) rules out adding an amplifier or a larger loop.
- Case parts are designed to print without supports; keep that true when editing geometry.
