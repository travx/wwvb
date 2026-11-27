#!/bin/bash
# Wiring check without instruments. Run as the normal user:  bash coil-test.sh
#
# Pulses GPIO 4 high for 1 s at a time, which makes the DRV8833 push DC through the coil.
# Hold a compass (or a phone compass app) at one end of the ferrite rod: the needle should kick
# on every pulse. A multimeter across AOUT1/AOUT2 should read about 5 V during a pulse and 0 V
# between pulses. A response proves GPIO 4 -> AIN1, nSLEEP, VM, GND and both coil leads.
# Pulses are kept short because the coil is 0.1 mm wire and is not meant to carry DC.
set -e
if pgrep -x txtempus >/dev/null; then
  echo "txtempus is running and owns GPIO 4. Stop it first: sudo systemctl stop wwvb"
  exit 1
fi
trap 'pinctrl set 4 ip pd; echo "GPIO 4 back to input, pulled down"' EXIT
for i in $(seq 1 10); do
  pinctrl set 4 op dh; echo "pulse $i: ON"; sleep 1
  pinctrl set 4 op dl; echo "pulse $i: off"; sleep 2
done
