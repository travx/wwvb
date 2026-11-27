// WWVB nightstand transmitter enclosure v2 — Raspberry Pi 2B/3B + DRV8833 + 60 kHz ferrite rod
// v2: Pi rotated 180° (SD card at the RIGHT end, next to the bay). USB/Ethernet exit the LEFT wall,
//     micro-USB power / HDMI / audio exit the BACK wall, GPIO header runs along the FRONT next to the rod.
// Units: mm.  Print: base open-side up, lid tray-side up. No supports needed.
// Tune the values in the PARAMETERS block, then render base() or lid().

// ---------------- PARAMETERS ----------------
wall      = 2.5;      // wall thickness
floor_t   = 2.5;      // floor thickness
pi_x      = 85;  pi_y = 56;        // Pi 3B board
pi_hole_dx = 58; pi_hole_dy = 49;  // Pi mounting hole pattern
pi_hole_off = 3.5;                 // hole inset from board corner
standoff_h = 6;  standoff_d = 6;  screw_hole_d = 2.3;   // M2.5 thread-forming
margin    = 2.5;      // clearance around the Pi board
ant_zone  = 16;       // depth of the antenna strip along the front wall
rod_d     = 12;       // ferrite rod diameter (saddle opening; 10 mm rod sits in it with slack)
rod_len   = 70;       // max rod length the saddles accommodate
saddle_sp = 48;       // spacing between the two saddles
saddle_h  = 12;       // height of saddle floor above the case floor (rod center ≈ saddle_h + rod_d/2)
inner_h   = 27;       // interior height (floor to underside of lid)
rabbet    = 2;        // lid seat depth
lid_t     = 3;        // lid plate thickness
rim_h     = 3;  rim_t = 2;   // watch-tray rim on top of the lid
drv_x = 22; drv_y = 18;      // DRV8833 breakout pocket
bay_w = 28;           // side bay (RIGHT end) that holds the DRV8833
usb_mu = 10.6; hdmi = 32; audio = 53.5;  // connector centres from the SD end of the board
fit = 0.3;            // lid-to-rabbet clearance
$fn = 48;

// ---------------- DERIVED ----------------
in_x = pi_x + 2*margin + bay_w;      // 118
in_y = pi_y + 2*margin + ant_zone;   // 77
out_x = in_x + 2*wall;               // 123
out_y = in_y + 2*wall;               // 82
out_h = floor_t + inner_h + rabbet;  // 31.5
pi_ox = wall + margin;               // Pi board origin (left wall side)
bay_x = wall + margin + pi_x + margin; // bay starts right of the Pi
pi_oy = wall + margin + ant_zone;    // Pi sits behind the antenna strip

module rounded_box(x, y, z, r = 3) {
  hull() for (ix = [r, x - r], iy = [r, y - r]) translate([ix, iy, 0]) cylinder(r = r, h = z);
}

module base() {
  difference() {
    rounded_box(out_x, out_y, out_h);
    // cavity
    translate([wall, wall, floor_t]) cube([in_x, in_y, inner_h + rabbet + 1]);
    // rabbet (lid seat) around the top
    translate([wall - rabbet, wall - rabbet, floor_t + inner_h]) cube([in_x + 2*rabbet, in_y + 2*rabbet, rabbet + 1]);
    // BACK wall: audio / HDMI / micro-USB power (board is flipped, so measure from its right end)
    translate([pi_ox + pi_x - audio - 6, out_y - wall - 1, floor_t + standoff_h - 1]) cube([audio - usb_mu + 12, wall + 2, 20]);
    // LEFT wall: USB x2 + Ethernet
    translate([-1, pi_oy - 1, floor_t + standoff_h - 1]) cube([wall + 2, pi_y + 2, 21]);
    // floor vents under the Pi
    for (i = [0:5]) translate([pi_ox + 12 + i*11, pi_oy + 8, -1]) cube([4, pi_y - 16, floor_t + 2]);
    // finger notch on front wall top for lid removal
    translate([out_x/2 - 8, -1, out_h - 4]) cube([16, wall + 2, 5]);
  }
  // Pi standoffs
  // holes are 3.5 and 61.5 mm from the SD end = from the RIGHT end of the board
  for (dx = [pi_x - pi_hole_off, pi_x - pi_hole_off - pi_hole_dx], dy = [pi_hole_off, pi_hole_off + pi_hole_dy])
    translate([pi_ox + dx, pi_oy + dy, floor_t])
      difference() { cylinder(d = standoff_d, h = standoff_h); cylinder(d = screw_hole_d, h = standoff_h + 1); }
  // antenna saddles along the front wall
  for (sx = [out_x/2 - saddle_sp/2, out_x/2 + saddle_sp/2])
    translate([sx, wall + ant_zone/2, floor_t]) saddle();
  // rod end stops (keep the rod from sliding)
  for (sx = [out_x/2 - rod_len/2 - 2, out_x/2 + rod_len/2]) translate([sx, wall, floor_t]) cube([2, ant_zone, saddle_h + rod_d/2 + 2]);
  // DRV8833 pocket pad in the right bay
  translate([bay_x + 1.5, pi_oy + (pi_y - drv_y)/2, floor_t]) drv_pad();
}

module saddle() {
  difference() {
    translate([-3, -ant_zone/2, 0]) cube([6, ant_zone, saddle_h + rod_d/2 + 2]);
    translate([-4, 0, saddle_h + rod_d/2]) rotate([0, 90, 0]) cylinder(d = rod_d, h = 8);
    translate([-4, -rod_d/2, saddle_h + rod_d/2]) cube([8, rod_d, rod_d]);
  }
}

module drv_pad() {
  difference() {
    cube([drv_x + 3, drv_y + 3, 3]);
    translate([1.5, 1.5, 1.5]) cube([drv_x, drv_y, 3]);
  }
}

module lid() {
  lx = in_x + 2*rabbet - 2*fit;  ly = in_y + 2*rabbet - 2*fit;
  difference() {
    union() {
      cube([lx, ly, lid_t]);
      // rim around the tray
      difference() {
        cube([lx, ly, lid_t + rim_h]);
        translate([rim_t, rim_t, lid_t]) cube([lx - 2*rim_t, ly - 2*rim_t, rim_h + 1]);
      }
      // low rail marking where 12 o'clock goes (directly above the rod)
      translate([rim_t, ant_zone + 2, lid_t]) cube([lx - 2*rim_t, 1.5, 1]);
    }
    // vent slots over the Pi
    for (i = [0:4]) translate([16 + i*14, ly - 30, -1]) cube([3, 20, lid_t + 2]);
  }
}

// ---------------- RENDER ----------------
// Uncomment one:
base();
// lid();
// translate([0, out_y + 15, 0]) lid();
