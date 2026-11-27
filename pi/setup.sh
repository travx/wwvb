#!/bin/bash
# One-time setup on the Pi (Raspberry Pi OS Lite 32-bit). Run as the normal user:  bash setup.sh
# Expects wwvb.service and txtempus-ook.patch next to it in the home directory. Safe to re-run.
set -e
sudo apt update && sudo apt install -y git build-essential cmake
cd ~
[ -d txtempus ] || git clone https://github.com/hzeller/txtempus.git
cd txtempus
# Stock txtempus keeps the carrier on GPIO 4 and signals bits by pulling GPIO 17 low through a
# resistor divider. This build has no divider (GPIO 4 drives the DRV8833 directly), so the patch
# makes "low power" mean carrier off, and makes "off" drive GPIO 4 low instead of floating it.
grep -q "H-bridge build" src/rpi-control.cc || patch -p1 < ~/txtempus-ook.patch
# upstream builds with CMake (no top-level Makefile); the binary lands in build/
cmake -S . -B build -DPLATFORM=rpi
cmake --build build
# quick smoke test (Ctrl-C to stop): prints each one-minute WWVB frame
# sudo ./build/txtempus -s WWVB -v
# without hardware or root: ./build/txtempus -s WWVB -n -v -r 1

# GPIO 4 boots as an input with a pull-up, which can hold the H-bridge on and push DC through
# the coil until txtempus starts. Drive it low from the firmware instead (applies from next boot).
grep -q '^gpio=4=' /boot/firmware/config.txt || echo 'gpio=4=op,dl' | sudo tee -a /boot/firmware/config.txt

# Avahi reports a false "Host name conflict" on this network and renames the Pi to <host>-2.local.
# Turning off its IPv6 side is the workaround; the restart reclaims the plain name.
sudo sed -i 's/^use-ipv6=yes/use-ipv6=no/' /etc/avahi/avahi-daemon.conf
sudo systemctl restart avahi-daemon

# The Pi has no RTC and boots with the clock from its last shutdown. Without this, time-sync.target
# is reached before NTP has answered and txtempus transmits that stale time for the first ~30 s.
sudo systemctl enable systemd-time-wait-sync

sudo cp ~/wwvb.service /etc/systemd/system/wwvb.service
sudo sed -i "s#/home/travis#$HOME#g" /etc/systemd/system/wwvb.service
sudo systemctl daemon-reload
sudo systemctl enable wwvb
sudo systemctl restart wwvb
systemctl status wwvb --no-pager
