#!/usr/bin/env python3
"""Check that the running transmitter is keying GPIO 4 with the right WWVB bits.

Run on the Pi as the normal user (needs the gpio group, not root):  python3 keying-check.py

Samples GPIO 4's function-select for 25 s and measures how long the carrier is off in each
second, then compares that with what txtempus says the frame for the current minute should be
(200 ms = 0, 500 ms = 1, 800 ms = marker). A mismatch on every second usually means the
transmitter is sending a different time from the Pi's clock.
"""
import mmap
import os
import re
import struct
import subprocess
import time

TXTEMPUS = os.path.expanduser("~/txtempus/build/txtempus")

fd = os.open("/dev/gpiomem", os.O_RDONLY | os.O_SYNC)
mem = mmap.mmap(fd, 4096, mmap.MAP_SHARED, mmap.PROT_READ)


def fsel4():
    """GPIO 4 function select: 4 = clock output, 1 = output (driven low), 0 = input."""
    return (struct.unpack("<I", mem[0:4])[0] >> 12) & 7


while time.time() % 60 > 28:  # leave room for 25 s inside one minute
    time.sleep(0.2)
while time.time() % 1 > 0.02:  # align to a second boundary
    pass
t0 = time.time()
minute = time.strftime("%Y-%m-%d %H:%M", time.localtime(t0))
off, seen, modes = {}, {}, set()
while time.time() - t0 < 25:
    s = int(time.time() % 60)
    f = fsel4()
    modes.add(f)
    seen[s] = seen.get(s, 0) + 1
    if f != 4:
        off[s] = off.get(s, 0) + 1
    time.sleep(0.002)

print(f"minute {minute}; function-select values seen: {sorted(modes)} (4=clock, 1=low, 0=input)")
dry = subprocess.run(
    [TXTEMPUS, "-s", "WWVB", "-n", "-v", "-r", "1", "-t", minute], capture_output=True, text=True
).stderr
expected = {int(a): b.count("_") * 100 for a, b in re.findall(r":(\d\d) \[([_#]+)\]", dry)}
ok = n = 0
for s in sorted(seen)[1:-1]:
    ms = round(1000 * off.get(s, 0) / seen[s])
    good = abs(ms - expected[s]) <= 40
    ok += good
    n += 1
    print(f":{s:02d} carrier off {ms:4d} ms   expected {expected[s]:3d} ms   {'ok' if good else 'MISMATCH'}")
print(f"{ok}/{n} seconds match")
