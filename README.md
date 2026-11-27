# WWVB nightstand transmitter

A tiny 60 kHz "repeater" for the radio-controlled Casio watches that can't hear Fort Collins from
inside the house. A Raspberry Pi generates the WWVB time code on a GPIO pin, a DRV8833 H-bridge
drives it into a small ferrite-rod antenna, and the watches sit on the lid overnight and sync in
their normal 2–5 AM window. Range is on the order of 8–10 inches; it is not meant to cover a room.

Started November 2026 after a Baby-G stayed on DST a week into standard time.

![The finished box with the lid off](pi_wwvb.jpg)

## Why

- The house has no west-facing windows and all double-paned glass; the watches never caught the signal.
- Casio's "AUTO DST" only flips on a successful reception, so a watch that never syncs is wrong by an hour twice a year.
- Phone-speaker apps (timestation) were tried earlier and rejected.
- No commercial product does this; the Canaduino ES100 kit is a *receiver*, not a transmitter.

## Watches this is for

| Watch | Module | Notes |
|---|---|---|
| Casio Oceanus OCW-S5000E-1AJF | 5603 | Multi Band 6 + Bluetooth. Home City NYC, DST **AT** |
| Casio Baby-G BGA-3000-7AJF | 5575 | Multi Band 6. Home City NYC, DST **AUTO** |
| G-Shock Mudmaster | 5594 | Multi Band 6 |

## Bill of materials

| Part | Notes |
|---|---|
| Raspberry Pi 2 Model B | txtempus supports Pi 1–4 (not Pi 5). Same board outline and header as a Pi 3 |
| [DRV8833 dual H-bridge breakout](https://www.amazon.com/dp/B07S4FVY9M) | 5-pack from Amazon, about $9. Only the A channel is used |
| [Tufgo WWVB receiver module (MAS6181B)](https://www.amazon.com/dp/B0H1GP9LSJ) | About $9 — bought **only for its 60 kHz ferrite rod + coil**. Receiver PCB unused |
| TP-Link TL-WN725N USB Wi-Fi | Works out of the box on Raspberry Pi OS (rtl8188eu in kernel) |
| 32 GB microSD | Raspberry Pi OS Lite, 32-bit (Pi 2 is ARMv7) |
| 5 V / 2.5 A micro-USB supply | |
| 5 female-to-female jumpers | |
| 4 × M2.5 × 6 mm screws | Thread straight into the printed standoffs |
| Printed case, 2 parts | `case/` — PLA, 0.2 mm, no supports |

No resistors or capacitors. Leave the module's tuning capacitor off; the H-bridge drives the coil directly.

The two links are the exact listings used (November 2026). Listings come and go, so if one is
dead, match on the description: any DRV8833 breakout, and any 60 kHz WWVB receiver module that
comes with a ferrite-rod antenna.

## Wiring

![wiring](diagrams/wiring_pi2b.png)

| DRV8833 | Pi header | |
|---|---|---|
| AIN1 / IN1 | pin 7 (GPIO 4) | 60 kHz carrier from txtempus |
| AIN2 / IN2 | pin 9 (GND) | held low |
| nSLEEP / EEP / SLP | pin 1 (3.3 V) | enables the chip |
| VCC / VM | pin 2 (5 V) | motor supply — the only 5 V wire |
| GND | pin 6 (GND) | |
| AOUT1 / AOUT2 | coil wires | polarity irrelevant |

BIN1/BIN2/BOUT1/BOUT2/ULT/FAULT stay empty.

Pins 1/2/6/7/9 are the first five positions at the SD-card end of the header. Pin 1 has the
square solder pad.

**Coil leads:** the red wire is enameled magnet wire — the color *is* the insulation, so the
twisted pair is fine (desirable, even). Strip the last 5 mm by tinning with a hot iron or scraping
to bright copper, then solder each lead to a short jumper or directly to the AOUT pads. Don't try
to jam the bare 0.1 mm wire into a female jumper; it will fatigue and snap. Don't nick the wire
where it leaves the coil.

## Case

![layout](diagrams/case_layout_v2.png)

123 × 82 × 31.5 mm, two prints. Full notes in [`case/CASE_README.md`](case/CASE_README.md).

- **Base v2** (`case/wwvb_case_base_v2.stl`): Pi with the **SD card at the right end**, GPIO header
  along the front beside the antenna strip, micro-USB/HDMI/audio through the back-wall slot,
  USB/Ethernet through the left-wall opening, DRV8833 pad in the right-hand bay. Ferrite rod in two
  saddles along the front wall between end stops (fits up to 70 × 12 mm).
- **Lid** (`case/wwvb_case_lid.stl`): drops into a 2 mm rabbet; shallow rimmed tray on top. Watches
  lie face-up with 12 o'clock against the low rail at the front edge, directly over the rod.
- `case/wwvb_case.scad` is the parametric source. `tools/build_case_stl.py` regenerates the base
  STL with trimesh + manifold3d if OpenSCAD isn't installed.
- An earlier v1 base had the power cutout on the wrong wall: the Pi's geometry forces micro-USB
  and the header onto opposite long edges, which v1 ignored. v2 fixes that; v1 is no longer included.

Assembly order: rod in saddles (hot glue on the bare ferrite) → DRV8833 taped into the bay pad →
Pi on standoffs → five jumpers → dongle, SD card, power → lid.

## Pi setup

1. Raspberry Pi Imager → **Raspberry Pi OS Lite (32-bit)**. In the settings pane: hostname
   `wwvb`, user + password, Wi-Fi SSID/password with country US, timezone
   America/New_York, SSH on. Raspberry Pi Connect not needed.
2. Boot, `ssh travis@wwvb.local`.
3. Copy `pi/setup.sh`, `pi/wwvb.service` and `pi/txtempus-ook.patch` to the home directory and run
   `bash setup.sh`. It installs build tools, clones, patches and builds
   [hzeller/txtempus](https://github.com/hzeller/txtempus), installs the systemd unit and starts it.

**Why txtempus is patched.** Stock txtempus leaves the 60 kHz carrier running on GPIO 4 and sends
each bit by pulling GPIO 17 low through a resistor divider. This build has no divider — GPIO 4
drives the DRV8833 directly — so unpatched it would transmit a bare carrier with no time code.
`pi/txtempus-ook.patch` switches the carrier fully off for the low-power part of each bit (on-off
keying) and drives GPIO 4 low, rather than floating it, whenever the carrier is off. `setup.sh` also
adds `gpio=4=op,dl` to `/boot/firmware/config.txt` so the pin is low from boot: left at its default
pull-up it can hold the H-bridge on and push DC through the coil.

`pi/coil-test.sh` is a wiring check that needs no root: it pulses DC through the coil so a compass
at the end of the rod kicks on each pulse (a G-Shock's compass works; an iPhone's did not).

Manual run for testing (prints each one-minute frame):

```
sudo ~/txtempus/build/txtempus -s WWVB -v
```

The Pi 2 has no RTC — it only knows the time after NTP syncs over Wi-Fi, which the unit file waits
for. Check `date` before trusting the output.

### Read-only SD card

The box gets unplugged without a shutdown, so the card is made read-only once setup is finished.
Raspberry Pi OS already keeps the journal and swap in RAM; this puts an overlay over the root
filesystem (all writes go to RAM and vanish at power-off) and mounts the boot partition read-only:

```
sudo raspi-config nonint enable_bootro && sudo raspi-config nonint enable_overlayfs && sudo reboot
```

Check with `findmnt /` (source should be `overlayroot`) and `findmnt /boot/firmware` (`ro`).

Nothing changed on the Pi persists while this is on — not `apt`, not edited files, not files copied
into the home directory. To make a change, turn it off, reboot, do the work, and turn it back on:

```
sudo raspi-config nonint disable_overlayfs && sudo reboot
# after the reboot, if the boot partition also needs to be writable (e.g. config.txt):
sudo raspi-config nonint disable_bootro && sudo reboot
```

## Using it

![A Citizen Eco-Drive on the lid after a successful receive](watch_test.jpg)

First real test, 27 November 2026: a Citizen Eco-Drive radio-controlled watch (H874) in manual
receive, 12 o'clock toward the front edge. The second hand on **OK** is the watch reporting a
successful reception.

- Watches on the lid at bedtime, 12 o'clock toward the front edge. They sync themselves between
  2 and 5 AM.
- Force a sync to test: Baby-G hold **D** 2 s (display shows `RC!`, 3–8 min, `ERR` = retry);
  Oceanus hold **B** until the second hand points to **R**.
- Baby-G: press **D** to see the last successful reception time. The DST flag clears on the first
  good sync.
- If syncs fail with the Wi-Fi dongle plugged in, switch the Pi to Ethernet to rule it out.

## Legal note

FCC Part 15.209 allows 40 µV/m at 300 m at 60 kHz. A ferrite rod driven from a 5 V H-bridge is
far below that beyond a few feet; this is the same approach as the published txtempus and
"Watch Tower" projects. Don't add an amplifier or a large loop.

## Layout of this folder

```
README.md                 this file
LICENSE                   GPL-3.0 (pi/txtempus-ook.patch modifies txtempus, which is GPL-3.0)
case/                     STLs, OpenSCAD source, print/assembly notes
diagrams/                 wiring and layout PNGs
pi/                       setup.sh, wwvb.service, txtempus patch, coil and keying checks
tools/                    Python that generated the STL and the diagrams
```
