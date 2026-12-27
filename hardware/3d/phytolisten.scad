// PhytoListen: one microphone stand and a 100 mm distance guide
// CAD drafted and rendered to STL. Not sliced or printed. Licence: CERN-OHL-P-2.0.
// Holds one AudioMoth USB Microphone in front of a potted stem. Print four stands (watered, drought,
// cut, empty pot) and one guide. The board is 35 x 40 mm. The maker publishes no board drawing: part
// positions here are read from product photos and the thickness is assumed, so measure yours before printing.
include <oasis_lib.scad>
part = "all";  // "all" or one of: base, arm, mic-holder, distance-guide

board_w = 35;      // across the rails
board_h = 40;      // along the rails
board_t = 1.6;     // bare board thickness (assumed)
rod     = 8;       // upright rod, 8 mm, about 300 mm long

grip  = 1.2;       // how far each rail covers the board edge
slotw = board_w + 0.5 + 2*mat_fit;
ledge = 9;         // board back face above the bed: 3 mm frame + 6 mm for the 4.3 mm headphone socket
slot  = board_t + 0.4 + 2*mat_fit;
lip   = 1.6;
rail  = 3;
hw    = slotw + 2*rail;          // 41.5
hd    = ledge + slot + lip;      // 12.6
hh    = 3 + board_h + 1;         // 44
pivot_y = -11;                   // tilt screw, below the holder
target  = 100;                   // microphone board face to stem

// Foot: heavy flat plate, rod socket near the back so the plate reaches under the arm.
module base() {
  bx = 30;
  difference() {
    union() {
      rbox_soft(110, 80, 5, 8, top=1);
      translate([bx, 40, 0]) cylinder(d=22, h=33);
      translate([bx, 40, 33 - eps]) cylinder(d1=22, d2=19, h=1.5);
      for (a=[0, 90, 180, 270]) translate([bx, 40, 0]) rotate(a) hull() {      // gussets
        translate([0, -2, 0]) cube([10, 4, 26]);
        translate([0, -2, 0]) cube([a == 0 ? 46 : 24, 4, 5]);
      }
    }
    translate([bx, 40, 4]) cylinder(d=rod + 0.3 + 2*mat_fit, h=40);
    translate([bx, 40, 29]) rotate([0, -90, 0]) cylinder(d=3.4, h=20);         // M4 screw cuts its own thread
    for (p=[[100, 10], [100, 70], [10, 10], [10, 70]]) translate(p) hole(4.3, 20);
  }
}

// Arm: split clamp on the rod, 60 mm reach, fork for the tilt screw.
module arm() {
  reach = 60; gap = 8.4; cheek = 4; w = 14;
  difference() {
    union() {
      rod_clamp(rod, w, 4);
      difference() {
        hull() {
          translate([-6, 0, 0]) cylinder(d=12, h=w);
          for (s=[-1, 1]) translate([-reach + 14, s*(gap/2 + cheek - 2), 0]) cylinder(r=2, h=w);
        }
        translate([0, 0, -1]) cylinder(d=rod + 0.3 + 2*mat_fit, h=w + 2);
      }
      hull() for (s=[-1, 1], x=[-reach + 14, -reach - 3]) translate([x, s*(gap/2 + cheek - 2), 0]) cylinder(r=2, h=w);
    }
    hull() for (x=[-17, -36]) translate([x, 0, -1]) cylinder(d=5, h=w + 2);    // lightening slot
    translate([-reach - 10, -gap/2, -1]) cube([21.5, gap, w + 2]);              // fork
    translate([-reach, 0, w/2]) rotate([90, 0, 0]) hole(4.3, 40);
  }
}

// Holder: prints on its back. Open centre and open front, so nothing stands before the microphone;
// the board slides in from the open end, USB socket outwards.
module mic_holder() {
  difference() {
    union() {
      difference() {
        rbox_soft(hw, hh, hd, 2.5, top=0.6);
        translate([rail + grip, 3 + 8, -1]) cube([slotw - 2*grip, hh - 11 - 6, hd + 2]);   // window
        translate([rail + grip, 3, 3]) cube([slotw - 2*grip, hh, hd]);                       // room behind the board
        translate([rail, 3, ledge]) cube([slotw, hh, slot]);                               // board slot
        translate([rail + slotw - 6, 3 + 12, 3]) cube([6, hh, hd - 3 - slot - lip + eps]);      // clears the slide switch and lights
        translate([rail + 8, -1, 3]) cube([slotw - 16, 5, hd]);                            // gap between the end stops
      }
      hull() {                                                                              // tilt lug
        translate([hw/2 - 4, 0, 0]) cube([8, 9, 3]);
        translate([hw/2 - 4, pivot_y - 2.5, 0]) cube([8, 5, 10]);
        translate([hw/2 - 4, pivot_y - 5, 2]) cube([8, 10, 6]);
      }
    }
    translate([hw/2, pivot_y, 5]) rotate([0, 90, 0]) hole(4.3, 20);
  }
}

// Guide: rests on the holder's front lips; its flat pocket stops at the stem. Remove before recording.
module distance_guide() {
  len = target - (hd - ledge - board_t);       // lips stand 2 mm in front of the board face
  difference() {
    union() {
      rbox(hw, 8, 3, 2);
      translate([hw/2 - 6, 0, 0]) cube([12, len, 3]);
      hull() {
        translate([hw/2 - 6, len - 12, 0]) cube([12, 4, 3]);
        translate([hw/2 - 11, len - 3, 0]) rbox(22, 9, 3, 2);
      }
    }
    translate([hw/2 - 7, len, -1]) cube([14, 20, 5]);
    hull() for (y=[16, len - 20]) translate([hw/2, y, -1]) cylinder(d=6, h=5);
  }
}

mat_scale() if (part == "base") base();
mat_scale() if (part == "arm") arm();
mat_scale() if (part == "mic-holder") mic_holder();
mat_scale() if (part == "distance-guide") distance_guide();
mat_scale() if (part == "all") {
  base();
  translate([70, 105, 0]) arm();
  translate([125, 20, 0]) mic_holder();
  translate([125, 75, 0]) distance_guide();
}
// Assembled view, for checking clearances only: tilt is the holder angle from upright.
module assembled(tilt=0) {
  base();
  translate([30, 40, 5]) cylinder(d=rod, h=160);
  translate([30, 40, 120]) rotate(180) arm();
  translate([90, 40, 127]) rotate([0, tilt, 0]) rotate([90, 0, 90]) translate([-hw/2, -pivot_y, -5]) mic_holder();
}
mat_scale() if (part == "assembled") assembled();
mat_scale() if (part == "clash") for (t=[-30, 0, 30]) intersection() {     // must be empty: arm against holder
  translate([30, 40, 120]) rotate(180) arm();
  translate([90, 40, 127]) rotate([0, t, 0]) rotate([90, 0, 90]) translate([-hw/2, -pivot_y, -5]) mic_holder();
}

// Board envelope read from the maker's straight-on product photos (35 x 40 mm at one scale both ways), plus
// a 4.3 mm tall headphone socket. Used only to check that the board slides in; not a printed part.
module board_envelope() {
  t = board_t;
  cube([board_w, board_h, t]);
  translate([2, 2, -2.2]) cube([28, 36, 2.3]);              // small parts and processor
  translate([29.8, 13.5, -2.5]) cube([5.2, 13, 2.6]);       // slide switch
  translate([31.5, 28, -1.2]) cube([3.4, 6, 1.3]);          // two lights
  translate([18.9, 26, -4.3]) cube([9.6, 15, 4.4]);         // headphone socket
  translate([8.4, 33.5, -3]) cube([7.6, 6, 3.1]);           // Micro-USB socket
}
mat_scale() if (part == "board-clash") intersection() {                  // must be empty: board sliding into the holder
  mic_holder();
  for (s=[0:4:44]) translate([rail + 0.25, 3 + 0.02 + s, ledge + 0.2]) board_envelope();
}
