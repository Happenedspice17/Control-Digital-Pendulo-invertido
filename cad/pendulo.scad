// Piezas impresas (PETG) — péndulo invertido sobre carro
// Ejes: x = riel, z = arriba, y = hacia el frente (lado del péndulo).
// Perfil 2020: cara frontal en y=0, centro en z=0.
// Exportar: openscad -D 'parte="carro"' -o carro.stl pendulo.scad
parte = "todo";  // ver lista al final
$fn = 64;

// ---- Medir y ajustar ----
perfil   = 20;      // 2020 V-slot
r_rueda  = 9.8;     // centro de rueda V (Ø24) a la cara del perfil -> 39.6 entre centros
d_rueda  = 24;
a_rueda  = 10.2;    // ancho de rueda
sep      = 7;       // separador rueda-placa (6 mm + arandela)
d_608    = 22.15;   // asiento 608ZZ a presión
enc_pcd  = 30;      // M3 del encoder: Ø30 y Ø28 (ranura cubre 26–34)
enc_boss = 21;      // escalón Ø20 x 5 del encoder
enc_d    = 39;
enc_l    = 36.5;
enc_eje  = 13;      // largo de eje sobre el escalón
mot_l    = 48;      // LDO Speedy Power 42STH48
d_var    = 8;       // varilla del péndulo
holg     = 0.2;

// ---- Derivados ----
t     = 6;                              // espesor de placas
y0    = sep - (perfil/2 - a_rueda/2);   // cara interior del carro (2.1)
zr    = perfil/2 + r_rueda;             // centro de ruedas (19.8)
zp    = 40;                             // eje del péndulo
zb    = -38;                            // tramo superior de correa (línea media)
rp    = 6.37;                           // radio primitivo GT2 20T
zpol  = zb - rp;                        // centro de poleas
yb    = -perfil/2;                      // plano de la correa
yp    = -perfil;                        // cara trasera del perfil
Lu    = 32;                             // soporte en U: cara de montaje -> cara del encoder

module cil_y(d, y1, y2, x=0, z=0) { translate([x, y1, z]) rotate([-90,0,0]) cylinder(d=d, h=y2-y1); }
module caja(x1,x2,y1,y2,z1,z2) { translate([x1,y1,z1]) cube([x2-x1,y2-y1,z2-z1]); }
module ranura_y(d, y1, y2, x, z, dx=0, dz=0) { hull() { cil_y(d,y1,y2,x-dx,z-dz); cil_y(d,y1,y2,x+dx,z+dz); } }

// Tornillos de la U (x, z relativos al eje)
u_tor = [for (x=[-22,22], z=[-2,14]) [x,z]];

// 2x608ZZ: cara de entrada en ya, s = sentido (+1/-1), largo 22
module asientos_608(ya, s, z) {
    y1 = min(ya, ya+s*22); y2 = max(ya, ya+s*22);
    cil_y(d_608, y1-0.1, y1+7);
    cil_y(d_608, y2-7, y2+0.1);
    cil_y(16, y1-1, y2+1);
}

// ---------- Piezas ----------
module carro() {
    difference() {
        union() {
            hull() for (x=[-40,40], z=[-50,zp+17]) cil_y(10, y0, y0+t, x, z);
            cil_y(34, y0+t-1, y0+22, 0, zp);
        }
        translate([0,0,zp]) asientos_608(y0, 1, 0);
        for (x=[-30,30]) {
            cil_y(5.2, y0-1, y0+t+1, x, zr);
            ranura_y(5.2, y0-1, y0+t+1, x, -zr, 0, 2);        // rueda inferior: precarga
        }
        for (p=u_tor) cil_y(3.4, y0-1, y0+t+1, p[0], zp+p[1]);
        for (x=[-13,13]) cil_y(3.4, y0-1, y0+t+1, x, -43.4);  // base del clamp
    }
}

// U para encoder E38S6: origen en el eje, cara de montaje y=0, encoder en y=-Lu
module soporte_u() {
    difference() {
        union() {
            caja(-25, 25, -Lu, -Lu+4, -22, 22);
            for (s=[-1,1]) caja(s>0?19:-25, s>0?25:-19, -Lu, 0, -7, 19);
        }
        cil_y(enc_boss, -Lu-1, -Lu+5);
        for (a=[90,210,330]) hull() for (r=[13,17]) cil_y(3.4, -Lu-1, -Lu+5, r*cos(a), r*sin(a));
        for (p=u_tor) cil_y(2.8, -14, 1, p[0], p[1]);                  // M3 autorroscante
    }
}

module base_clamp() {
    difference() {
        caja(-16, 16, -19.5, y0, -48, zb-0.75);
        for (x=[-11:2:11]) caja(x-0.6, x+0.6, yb-3.5, yb+3.5, zb-1.6, zb);   // dientes GT2
        for (x=[-8,8], y=[-16.3,-2.5]) translate([x,y,-49]) cylinder(d=2.8, h=12);
        for (x=[-13,13]) cil_y(2.8, -10, y0+1, x, -43.4);
    }
}

module clamp_correa() {   // z=0 apoya sobre el lomo de la correa
    difference() {
        caja(-12, 12, -19.5, 1, 0, 4);
        for (x=[-8,8], y=[-16.3,-2.5]) translate([x,y,-1]) cylinder(d=3.4, h=6);
    }
}

module cubo() {   // origen = eje del péndulo; y local 0..24
    difference() {
        caja(-11, 11, 0, 24, -13, 44);
        cil_y(8+holg, -1, 25);
        caja(-0.6, 0.6, -1, 25, -14, 0);
        for (p=[[12,-8],[20,30]]) {        // [y, z]: eje y varilla
            translate([-12, p[0], p[1]]) rotate([0,90,0]) cylinder(d=3.4, h=24);
            translate([8, p[0], p[1]]) rotate([0,90,0]) cylinder(d=6.6, h=4, $fn=6);
        }
        translate([0, 12, 8]) cylinder(d=d_var+holg, h=40);
        caja(-0.6, 0.6, 12, 25, 14, 45);
    }
}

// Placa en la cara trasera del perfil; centro de polea en x=0. Tornillos hacia -x.
module placa_extremo(ranuras) {
    difference() {
        union() {
            hull() for (x=[-40,22], z=[-6,6]) cil_y(8, yp-t, yp, x, z);
            hull() { caja(-26, 26, yp-t, yp, zpol-27, zpol); caja(-26, 22, yp-t, yp, -10, 10); }
            for (x=[-26,22]) caja(x, x+4, yp-t-10, yp, zpol-27, -10);
        }
        for (x=[-14,-34]) ranura_y(5.4, yp-t-11, yp+1, x, 0, ranuras?5:0, 0);
    }
}

module soporte_motor() {
    difference() {
        placa_extremo(false);
        cil_y(23, yp-t-1, yp+1, 0, zpol);
        for (dx=[-15.5,15.5], dz=[-15.5,15.5]) cil_y(3.4, yp-t-1, yp+1, dx, zpol+dz);
    }
}

module soporte_encoder_x() {   // también es el tensor (ranuras en x)
    difference() {
        union() {
            placa_extremo(true);
            caja(-26, 26, yp-22, yp, zpol-11, zpol+21);
        }
        translate([0,0,zpol]) asientos_608(yp, -1, 0);
        for (p=u_tor) {
            cil_y(3.4, yp-23, yp+1, p[0], zpol+p[1]);
            cil_y(6.2, yp-9, yp+1, p[0], zpol+p[1]);               // M3x25
        }
    }
}

// ---------- Hardware (solo para revisar) ----------
module hw_perfil(L=700) caja(-L/2, L/2, -perfil, 0, -perfil/2, perfil/2);
module hw_ruedas(c=0) for (x=[-30,30], z=[-zr,zr]) cil_y(d_rueda, yb-a_rueda/2, yb+a_rueda/2, c+x, z);
module hw_encoder(ye, z, x=0) {           // cara en ye, cuerpo hacia -y
    cil_y(enc_d, ye-enc_l, ye, x, z);
    cil_y(20, ye, ye+5, x, z);
    cil_y(6, ye+5, ye+5+enc_eje, x, z);
}
module hw_acople(y1, x, z) cil_y(19, y1-25, y1, x, z);
module hw_motor(x) { caja(x-21, x+21, yp-t-mot_l, yp-t, zpol-21, zpol+21); cil_y(5, yp-t, yp-t+24, x, zpol); }
module hw_polea(x) cil_y(16, yb-8, yb+8, x, zpol);
module hw_correa(x1, x2) {
    caja(x1, x2, yb-3, yb+3, zb-0.6, zb+0.6);
    caja(x1, x2, yb-3, yb+3, zpol-rp-0.6, zpol-rp+0.6);
}
module hw_varilla(c, ang) translate([c, y0+23+12, zp]) rotate([0,ang,0]) translate([0,0,8]) cylinder(d=d_var, h=400);

// Tornillo Allen a lo largo de y: cabeza apoyada en ya, cuerpo hacia s (+1/-1)
module tor_y(m, L, x, ya, z, s, hh=0) {
    h = hh>0 ? hh : m;
    cil_y(m*1.6, min(ya, ya-s*h), max(ya, ya-s*h), x, z);
    cil_y(m, min(ya, ya+s*L), max(ya, ya+s*L), x, z);
}
module tuerca_y(m, x, y1, z) translate([x, y1, z]) rotate([-90,0,0]) cylinder(d=m*2/cos(30)*0.8, h=m*0.8, $fn=6);
module enc_tornillos(yw, z, x=0) for (a=[90,210,330]) tor_y(3, 8, x+15*cos(a), yw, z+15*sin(a), -1);

module hw_tornillos_carro() {
    for (x=[-30,30], z=[-zr,zr]) {
        tor_y(5, 30, x, yb-a_rueda/2, z, 1, 2.75);                      // M5x30 cabeza botón desde atrás
        difference() { cil_y(8, yb+a_rueda/2, y0, x, z); cil_y(5.2, yb, y0+1, x, z); }  // separador
        tuerca_y(5, x, y0+t, z);
    }
    for (p=u_tor) tor_y(3, 16, p[0], y0+t, zp+p[1], -1);              // U al carro
    enc_tornillos(y0-Lu+4, zp);                                          // encoder a la U
    for (x=[-13,13]) tor_y(3, 16, x, y0+t, -43.4, -1);                  // base del clamp
    for (x=[-8,8], y=[-16.3,-2.5]) translate([x, y, zb+0.63+4]) {       // clamp M3x12
        cylinder(d=5, h=3); translate([0,0,-12]) cylinder(d=3, h=12);
    }
}
module hw_tornillos_cubo() {   // relativo al pivote
    for (p=[[12,-8],[20,30]]) translate([0, y0+23+p[0], p[1]]) {
        translate([-14,0,0]) rotate([0,90,0]) cylinder(d=5, h=3);
        translate([-11,0,0]) rotate([0,90,0]) cylinder(d=3, h=20);
        translate([8,0,0]) rotate([0,90,0]) cylinder(d=5.5/cos(30), h=2.4, $fn=6);
    }
}
module hw_tornillos_fijo() {
    for (dx=[-15.5,15.5], dz=[-15.5,15.5]) tor_y(3, 10, xm+dx, yp, zpol+dz, -1);   // motor
    for (x=[xm+14, xm+34, xe-14, xe-34]) tor_y(5, 10, x, yp-t, 0, 1);              // a tuerca T
    for (p=u_tor) tor_y(3, 25, xe+p[0], yp-9, zpol+p[1], -1);                       // U x (M3x25)
    enc_tornillos(yp-22-Lu+4, zpol, xe);
}

// ---------- Ensamble ----------
xm = -280; xe = 280;                     // centros de poleas
module movil(c) {
    translate([c,0,0]) {
        carro();
        translate([0, y0, zp]) soporte_u();
        base_clamp();
        translate([0,0,zb+0.63]) clamp_correa();
        translate([0, y0+23, zp]) cubo();
    }
}
module fijo() {
    translate([xm,0,0]) mirror([1,0,0]) soporte_motor();
    translate([xe,0,0]) { soporte_encoder_x(); translate([0, yp-22, zpol]) soporte_u(); }
}
module hw_movil(c) {
    hw_ruedas(c);
    hw_encoder(y0-Lu, zp, c);
    hw_acople(y0-0.5, c, zp);
}
module hw_fijo() {
    hw_perfil();
    hw_motor(xm); hw_polea(xm); hw_polea(xe);
    hw_correa(xm, xe);
    hw_encoder(yp-22-Lu, zpol, xe);
    hw_acople(yp-22.5, xe, zpol);
}

if (parte=="carro")             rotate([90,0,0]) translate([0,-y0,0]) carro();
if (parte=="soporte_u")         rotate([90,0,0]) translate([0,Lu,0]) soporte_u();
if (parte=="base_clamp")        translate([0,0,48]) base_clamp();
if (parte=="clamp_correa")      clamp_correa();
if (parte=="cubo")              rotate([90,0,0]) cubo();
if (parte=="soporte_motor")     rotate([-90,0,0]) translate([0,-yp,0]) soporte_motor();
if (parte=="soporte_encoder_x") rotate([-90,0,0]) translate([0,-yp,0]) soporte_encoder_x();
if (parte=="todo") {
    movil(0); fijo();
    %hw_movil(0); %hw_fijo();
    %hw_varilla(0, 0);
}
