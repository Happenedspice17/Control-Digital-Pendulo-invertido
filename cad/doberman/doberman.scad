// Doberman para la punta del péndulo: original escalado, hueso en el hocico y barreno en la base.
alto  = 35;     // altura final (mm); con menos, el cuello queda delgado para la varilla
d_var = 6.3;    // barreno de la varilla
prof  = 10;     // profundidad del barreno
eje   = [118, 133];   // barreno: desde la base plana hacia arriba, bajo el cuello (mm del STL original)
s     = alto / 129.99;

// Hueso atravesado en el hocico; rellena el corte cilíndrico original (eje Y)
boca_c = [165.8, 69.3];
boca_r = 7.2;
module hueso(largo=46, r_bola=6) {
    translate([boca_c[0], eje[1], boca_c[1]]) {
        rotate([90, 0, 0]) cylinder(r=boca_r+0.3, h=largo, center=true, $fn=48);
        for (y=[-1, 1], x=[-1, 1]) translate([x*5, y*largo/2, 0]) sphere(r=r_bola, $fn=32);
    }
}

difference() {
    scale(s) translate([-eje[0], -eje[1], 0]) union() {
        import("doberman_original.stl", convexity=10);
        hueso();
    }
    translate([0, 0, -1]) cylinder(d=d_var, h=prof+1, $fn=64);
}
