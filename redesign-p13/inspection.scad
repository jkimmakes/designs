family=is_undef(family)?"daily":family;
scene=is_undef(scene)?"changes":scene;
if(scene=="changes") {
    color([.14,.14,.15]) intersection() {
        import(str("exports/",family,"_slider_PETG.stl"));
        import(str("../redesign-p12/exports/",family,"_slider_PETG.stl"));
    }
    color([.96,.55,.18]) difference() {
        import(str("exports/",family,"_slider_PETG.stl"));
        import(str("../redesign-p12/exports/",family,"_slider_PETG.stl"));
    }
}
if(scene=="seated") {
    color([.5,.51,.52]) import(str("../redesign-p12/exports/",family,"_receiver_PLA.stl"));
    color([.14,.14,.15]) import(str("exports/",family,"_seated_INSPECTION.stl"));
}
