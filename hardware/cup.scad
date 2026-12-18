// Dimensions in mm. Cover is a transport cap. Remove for a scan inside the hood.
part = "cup";
inside = 40;
depth = 18;
wall = 2.4;
clearance = 0.4;
$fn = 120;
// Revision 3: rounded rim, 0.6 mm chamfer on the bed edge, 1 mm fillet where the floor meets the wall
// (easier to clean). Bore, depth, wall and floor are unchanged.
module vessel(inner, height) {
    od = inner + 2*wall; top = height + wall; r = 1;
    rotate_extrude() difference() {
        union() {
            polygon([[0, 0], [od/2 - 0.6, 0], [od/2, 0.6], [od/2, top - r], [inner/2, top - r], [inner/2, wall], [0, wall]]);
            hull() for (x = [inner/2 + r, od/2 - r]) translate([x, top - r]) circle(r = r);   // half-round rim
            translate([inner/2 - r, wall]) square([r, r]);                                    // floor fillet ...
        }
        translate([inner/2 - r, wall + r]) circle(r = r);                                     // ... radius
    }
}
if (part == "cup") vessel(inside,depth);
if (part == "cover") vessel(inside+2*wall+2*clearance,6);
