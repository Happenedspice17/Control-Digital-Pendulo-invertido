// Doberman para la punta del péndulo: original escalado, hueso en el hocico y barreno en la base.
alto  = 35;     // altura final (mm); con menos, el cuello queda delgado para la varilla
d_var = 6.3;    // barreno de la varilla
prof  = 10;     // profundidad del barreno
eje   = [118, 133];   // barreno: desde la base plana hacia arriba, bajo el cuello (mm del STL original)
s     = alto / 129.99;

// Hueso atravesado en el hocico; rellena el corte cilíndrico original (eje Y)
boca_c = [165.8, 69.3];
boca_r = 7.2;
module hueso(largo=60, r_bola=8, sep=6.5, ang=15) {
    r = boca_r + 0.3;
    module punta()
        for (z=[-1, 1]) hull() {
            translate([0, -10, 0]) rotate([90, 0, 0]) cylinder(r=r, h=0.1, $fn=48);
            translate([0, 0, z*sep]) sphere(r=r_bola, $fn=40);
        }
    translate([boca_c[0], eje[1], boca_c[1]]) rotate([0, ang, 0]) {
        rotate([90, 0, 0]) cylinder(r=r, h=largo-20, center=true, $fn=48);
        for (m=[0, 1]) mirror([0, m, 0]) translate([0, largo/2 - r_bola, 0]) punta();
    }
}

difference() {
    scale(s) translate([-eje[0], -eje[1], 0]) union() {
        import("doberman_original.stl", convexity=10);
        hueso();
    }
    translate([0, 0, -1]) cylinder(d=d_var, h=prof+1, $fn=64);
}
