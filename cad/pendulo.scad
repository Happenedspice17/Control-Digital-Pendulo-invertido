// Piezas impresas (PETG) — péndulo invertido sobre carro
// Ejes: x = riel, z = arriba, y = hacia el frente. Perfil: cara frontal en y=0, centro en z=0.
// Exportar: openscad -D 'parte="carro"' -o carro.stl pendulo.scad
parte = "todo";  // carro | cubo | soporte_motor | soporte_encoder_x | clamp_correa | todo
$fn = 64;

// ---- Medir y ajustar ----
perfil_a = 20;      // fondo del perfil (y)
perfil_h = 40;      // alto del perfil (z), 2040 V-slot
r_rueda  = 9.8;     // centro rueda V sólida (Ø24) a la cara del perfil -> 59.6 entre centros
sep      = 6;       // separador rueda-placa
d_608    = 22.15;   // asiento 608ZZ (ajuste a presión)
enc_pcd  = 30;      // círculo de tornillos M3 del encoder (ranurado ±2 mm)
enc_boss = 22;      // hueco central del encoder
holg     = 0.2;

// ---- Derivados ----
t     = 6;                          // espesor de placas
y0    = sep - (perfil_a/2 - 5.5);   // cara interior del carro
zr    = perfil_h/2 + r_rueda;       // centro de ruedas
zp    = 50;                         // eje del péndulo
zb    = -48;                        // línea de la correa (tramo superior)
zpol  = zb - 6.37;                  // centro de poleas GT2 20T
yb    = -perfil_a/2;                // plano de la correa

module cil_y(d, y1, y2, x=0, z=0) { translate([x, y1, z]) rotate([-90,0,0]) cylinder(d=d, h=y2-y1); }
module caja(x1,x2,y1,y2,z1,z2) { translate([x1,y1,z1]) cube([x2-x1,y2-y1,z2-z1]); }
module ranura_y(d, y1, y2, x, z, dx=0, dz=0) { hull() { cil_y(d,y1,y2,x-dx,z-dz); cil_y(d,y1,y2,x+dx,z+dz); } }

// Alojamiento de 2x608ZZ: cara exterior en ya, profundidad 22 hacia s (+1/-1)
module alojamiento(ya, s, z) {
    difference() {
        children();
        cil_y(d_608, ya-s*0.1-(s>0?0:7), ya+(s>0?7:0.1), 0, z);
        cil_y(d_608, ya+s*15-(s>0?0:7.1), ya+s*15+(s>0?7.1:0), 0, z);
        cil_y(16, min(ya,ya+s*22)-1, max(ya,ya+s*22)+1, 0, z);
    }
}

// Pared para el encoder a distancia; ye = cara donde apoya el encoder, s = hacia dónde sale el cuerpo
module pared_encoder(ya, ye, s, z) {
    difference() {
        union() {
            caja(-22, 22, min(ye, ye-s*4), max(ye, ye-s*4), z-22, z+22);
            for (x=[-16,12]) caja(x, x+4, min(ya,ye), max(ya,ye), z-16, z+16);
        }
        cil_y(enc_boss, min(ye,ye-s*4)-1, max(ye,ye-s*4)+1, 0, z);
        for (a=[90,210,330]) { r=enc_pcd/2;
            hull() for (dr=[-2,2]) cil_y(3.4, min(ye,ye-s*4)-1, max(ye,ye-s*4)+1, (r+dr)*cos(a), z+(r+dr)*sin(a)); }
    }
}

module carro() {
    alojamiento(y0, 1, zp) difference() {
        union() {
            hull() for (x=[-40,40], z=[-55,zp+17]) cil_y(10, y0, y0+t, x, z);
            cil_y(34, y0+t-1, y0+22, 0, zp);
            caja(-12, 12, -21, y0+1, -58, zb-0.75);                       // repisa del clamp
            pared_encoder(y0, -26, -1, zp);
        }
        for (x=[-30,30]) {
            cil_y(5.2, y0-1, y0+t+1, x, zr);
            ranura_y(5.2, y0-1, y0+t+1, x, -zr, 0, 2);
        }
        for (x=[-11:2:11]) caja(x-0.5, x+0.5, yb-3.5, yb+3.5, zb-1.6, zb);   // dientes GT2
        for (x=[-8,8], y=[-17.5,-2.5]) translate([x,y,-60]) cylinder(d=2.8, h=20); // M3 autorroscante
    }
}

module clamp_correa() {
    difference() {
        caja(-12, 12, -21, 1, 0, 4);
        for (x=[-8,8], y=[-17.5,-2.5]) translate([x,y,-1]) cylinder(d=3.4, h=6);
    }
}

module cubo() {   // centro = eje del péndulo; y local 0..24
    difference() {
        caja(-11, 11, 0, 24, -13, 44);
        cil_y(8+holg, -1, 25, 0, 0);
        caja(-0.6, 0.6, -1, 25, -14, 0);
        translate([-12, 12, -8]) rotate([0,90,0]) cylinder(d=3.4, h=24);
        translate([8, 12, -8]) rotate([0,90,0]) cylinder(d=6.6, h=4, $fn=6);
        translate([-12, 12, 30]) rotate([0,90,0]) cylinder(d=3.4, h=24);
        translate([8, 12, 30]) rotate([0,90,0]) cylinder(d=6.6, h=4, $fn=6);
        translate([0, 12, 8]) cylinder(d=8+holg, h=40);              // varilla Ø8
        caja(-0.6, 0.6, 12, 25, 14, 45);
    }
}

// Placa trasera fijada a la cara posterior del perfil (y=-perfil_a); centro de polea en x=0
module placa_extremo(ranuras) {
    yp = -perfil_a;
    difference() {
        union() {
            hull() for (x=[-40,22], z=[16,-16]) cil_y(8, yp-t, yp, x, z);
            hull() { caja(-26, 26, yp-t, yp, zpol-27, zpol); caja(-26, 22, yp-t, yp, -20, 20); }
            for (x=[-26,22]) caja(x, x+4, yp-t-10, yp, zpol-27, -10);
        }
        for (x=[-14,-34], z=[-10,10]) ranura_y(5.4, yp-t-11, yp+1, x, z, ranuras?5:0, 0);
    }
}

module soporte_motor() {
    yp = -perfil_a;
    difference() {
        placa_extremo(false);
        cil_y(23, yp-t-1, yp+1, 0, zpol);
        for (dx=[-15.5,15.5], dz=[-15.5,15.5]) cil_y(3.4, yp-t-1, yp+1, dx, zpol+dz);
        caja(-21.5, 21.5, yp-t-12, yp-t, zpol-22, zpol+22);           // cuerpo del motor
    }
}

module soporte_encoder_x() {
    yp = -perfil_a;
    alojamiento(yp, -1, zpol) union() {
        difference() { placa_extremo(true); caja(-22, 22, yp-t-12, yp-t, zpol-22, zpol+22); }
        cil_y(34, yp-22, yp, 0, zpol);
        pared_encoder(yp-22, yp-50, 1, zpol);
    }
}

// Orientación de impresión
if (parte=="carro")             rotate([90,0,0]) translate([0,-y0,0]) carro();
if (parte=="cubo")              rotate([90,0,0]) cubo();
if (parte=="soporte_motor")     rotate([-90,0,0]) translate([0,perfil_a,0]) soporte_motor();
if (parte=="soporte_encoder_x") rotate([-90,0,0]) translate([0,perfil_a,0]) soporte_encoder_x();
if (parte=="clamp_correa")      clamp_correa();
if (parte=="todo") {
    color("silver") caja(-300, 300, -perfil_a, 0, -perfil_h/2, perfil_h/2);
    carro();
    translate([0,0,zb]) clamp_correa();
    translate([0, y0+23, zp]) cubo();
    translate([-280,0,0]) mirror([1,0,0]) soporte_motor();
    translate([280,0,0]) soporte_encoder_x();
}
