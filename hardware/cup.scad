// Dimensions in mm. Cover is a transport cap. Remove for a scan inside the hood.

// ---------- material profile: https://oasisagritech.org/designs/print-guide/ ----------
// Starting values, not print-tested. Export mating parts with the same profile.
material_profile = "PLA_BENCH";  // "PLA_BENCH" (geometry as drawn) | "PETG_FIELD" | "ASA_FIELD"
shrink_comp = -1;                // added size in percent; -1 = profile value (ASA 0.3, others 0)
fit_clearance = -1;              // added radial clearance in mm on sliding and snap fits; -1 = profile value
mat_shrink = shrink_comp >= 0 ? shrink_comp : material_profile == "ASA_FIELD" ? 0.3 : 0;
mat_fit = fit_clearance >= 0 ? fit_clearance : material_profile == "ASA_FIELD" ? 0.2 : material_profile == "PETG_FIELD" ? 0.1 : 0;
assert(material_profile == "PLA_BENCH" || material_profile == "PETG_FIELD" || material_profile == "ASA_FIELD", "unknown material_profile");
module mat_scale() { scale((1 + mat_shrink / 100) * [1, 1, 1]) children(); }
part = "cup";
inside = 40;
depth = 18;
wall = 2.4;
clearance = 0.4 + mat_fit;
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
mat_scale() if (part == "cup") vessel(inside,depth);
mat_scale() if (part == "cover") vessel(inside+2*wall+2*clearance,6);
