// Dimensions in mm. Cover is a transport cap. Remove for a scan inside the hood.
part = "cup";
inside = 40;
depth = 18;
wall = 2.4;
clearance = 0.4;
$fn = 120;
module vessel(inner, height) {
    difference() {
        cylinder(d=inner+2*wall,h=height+wall);
        translate([0,0,wall]) cylinder(d=inner,h=height+0.2);
    }
}
if (part == "cup") vessel(inside,depth);
if (part == "cover") vessel(inside+2*wall+2*clearance,6);
