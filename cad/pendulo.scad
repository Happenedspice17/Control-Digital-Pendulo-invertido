// Piezas impresas (PETG) — péndulo invertido sobre carro, versión mínima
// Sin ejes, rodamientos ni acoples: la varilla va directo al eje del encoder θ
// y el encoder x es la polea loca.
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
enc_pcd  = 30;      // M3 del encoder: Ø30 y Ø28 (ranura cubre 26–34)
enc_boss = 21;      // escalón Ø20 x 5 del encoder
enc_d    = 39;
enc_l    = 36.5;
enc_eje  = 13;      // largo de eje sobre el escalón
mot_l    = 48;      // LDO Speedy Power 42STH48
d_var    = 6;       // varilla del péndulo (antes el plumón de 8 mm)
l_m5     = 40;      // tornillos de las ruedas (M5×40: la punta sale 13 mm por delante de la tuerca)
yv       = 20.4;    // centro de la varilla en el cubo (libra las puntas de los M5×40 al girar)
dientes  = 20;      // polea GT2 del encoder x (impresa o del Chiron)
holg     = 0.2;

// ---- Derivados ----
t     = 6;                              // espesor de placas
y0    = sep - (perfil/2 - a_rueda/2);   // cara interior del carro (2.1)
zr    = perfil/2 + r_rueda;             // centro de ruedas (19.8)
zp    = 42;                             // eje del péndulo (= eje del encoder θ)
zb    = -38;                            // tramo superior de correa (línea media)
rp    = 6.37;                           // radio primitivo GT2 20T
zpol  = zb - rp;                        // centro de poleas
yb    = -8;                             // plano de la correa (centro de dientes de las poleas)
yp    = -perfil;                        // cara trasera del perfil
yc    = y0 + t + 3.5;                   // cara trasera del cubo (libra cabezas M3 del encoder)

module cil_y(d, y1, y2, x=0, z=0) { translate([x, y1, z]) rotate([-90,0,0]) cylinder(d=d, h=y2-y1); }
module caja(x1,x2,y1,y2,z1,z2) { translate([x1,y1,z1]) cube([x2-x1,y2-y1,z2-z1]); }
module ranura_y(d, y1, y2, x, z, dx=0, dz=0) { hull() { cil_y(d,y1,y2,x-dx,z-dz); cil_y(d,y1,y2,x+dx,z+dz); } }

// Encoder E38S6 por su cara: escalón Ø20 + 3 ranuras M3 (Ø28 y Ø30)
module hueco_encoder(y1, y2, x, z) {
    cil_y(enc_boss, y1-1, y2+1, x, z);
    for (a=[90,210,330]) hull() for (r=[13,17]) cil_y(3.4, y1-1, y2+1, x+r*cos(a), z+r*sin(a));
}

// ---------- Piezas ----------
module carro() {   // encoder θ atornillado a la cara trasera, eje hacia el frente
    difference() {
        hull() for (x=[-40,40], z=[-50,zp+15]) cil_y(10, y0, y0+t, x, z);
        hueco_encoder(y0, y0+t, 0, zp);
        for (x=[-30,30]) {
            cil_y(5.2, y0-1, y0+t+1, x, zr);
            ranura_y(5.2, y0-1, y0+t+1, x, -zr, 0, 2);        // rueda inferior: precarga
        }
        for (x=[-13,13]) cil_y(3.4, y0-1, y0+t+1, x, -43.4);  // base del clamp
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

// Cubo: abraza el eje Ø6 del encoder (8.5 mm) y la varilla, que pasa por delante del eje.
// Origen = eje del encoder; y local 0 = cara trasera del cubo.
module cubo() {
    ye = enc_eje + 5 - (yc - y0);      // largo de eje dentro del cubo
    difference() {
        caja(-9, 9, 0, yv+9.6, -12, 31);       // alto 31: libra las tuercas de las ruedas al girar
        cil_y(6+holg, -1, ye+0.5);
        caja(-0.6, 0.6, -1, ye+0.5, -13, 0);                   // ranura del eje
        translate([0, yv, -13]) cylinder(d=d_var+holg, h=45);   // varilla
        caja(-0.6, 0.6, yv, yv+11, -13, 32);                     // ranura de la varilla
        for (p=[[ye/2,-8],[yv+7.1,-6],[yv+7.1,24]]) {               // [y, z] tornillos M3
            translate([-10, p[0], p[1]]) rotate([0,90,0]) cylinder(d=3.4, h=20);
            translate([6.6, p[0], p[1]]) rotate([0,90,0]) cylinder(d=6.6, h=3, $fn=6);
        }
    }
}

// Polea GT2 impresa para el eje Ø6 del encoder x (si no usas la del Chiron agrandada a 6 mm).
// Entra a presión en el eje: sin prisionero.
// y local 0 = cara del lado del cubo
module polea_gt2() {
    pd = dientes * 2 / PI; od = pd - 0.508;
    difference() {
        union() {
            cylinder(d=14, h=7);
            translate([0,0,7]) cylinder(d=od+3, h=1);
            translate([0,0,8]) difference() {
                cylinder(d=od, h=7, $fn=dientes*6);
                for (i=[0:dientes-1]) rotate(i*360/dientes) translate([od/2-0.1, 0, -1]) cylinder(d=1.25, h=9, $fn=16);
            }
            translate([0,0,15]) cylinder(d=od+3, h=1);
        }
        translate([0,0,-1]) cylinder(d=6+holg, h=18);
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
        for (dx=[-15.5,15.5], dz=[-15.5,15.5]) {
            cil_y(3.4, yp-t-1, yp+1, dx, zpol+dz);
            cil_y(6.2, yp-3, yp+1, dx, zpol+dz);            // avellanado: cabezas al ras (libra el clamp)
        }
    }
}

module soporte_encoder_x() {   // el encoder x es la polea loca; ranuras en x = tensor
    difference() {
        placa_extremo(true);
        hueco_encoder(yp-t, yp, 0, zpol);
    }
}

// ---------- Hardware (solo para revisar) ----------
module hw_perfil(L=700) caja(-L/2, L/2, -perfil, 0, -perfil/2, perfil/2);
module hw_ruedas(c=0) for (x=[-30,30], z=[-zr,zr]) cil_y(d_rueda, -perfil/2-a_rueda/2, -perfil/2+a_rueda/2, c+x, z);
module hw_encoder(ye, z, x=0) {           // cara en ye, cuerpo hacia -y
    cil_y(enc_d, ye-enc_l, ye, x, z);
    cil_y(20, ye, ye+5, x, z);
    cil_y(6, ye+5, ye+5+enc_eje, x, z);
}
module hw_motor(x) { caja(x-21, x+21, yp-t-mot_l, yp-t, zpol-21, zpol+21); cil_y(5, yp-t, yp-t+24, x, zpol); }
module hw_polea(x) cil_y(16, yb-8, yb+8, x, zpol);
module hw_correa(x1, x2) {
    caja(x1, x2, yb-3, yb+3, zb-0.6, zb+0.6);
    caja(x1, x2, yb-3, yb+3, zpol-rp-0.6, zpol-rp+0.6);
}
module hw_varilla(c, ang) translate([c, yc+yv, zp]) rotate([0,ang,0]) translate([0,0,26.5]) cylinder(d=d_var, h=150);   // plumón 150 mm, 4.5 mm dentro del cubo

// Tornillo Allen a lo largo de y: cabeza apoyada en ya, cuerpo hacia s (+1/-1)
module tor_y(m, L, x, ya, z, s, hh=0) {
    h = hh>0 ? hh : m;
    cil_y(m*1.6, min(ya, ya-s*h), max(ya, ya-s*h), x, z);
    cil_y(m, min(ya, ya+s*L), max(ya, ya+s*L), x, z);
}
module tuerca_y(m, x, y1, z) translate([x, y1, z]) rotate([-90,0,0]) cylinder(d=m*2/cos(30)*0.8, h=m*0.8, $fn=6);
module enc_tornillos(yw, z, x=0) for (a=[90,210,330]) tor_y(3, 10, x+15*cos(a), yw, z+15*sin(a), -1);

module hw_tornillos_carro() {
    for (x=[-30,30], z=[-zr,zr]) {
        tor_y(5, l_m5, x, -perfil/2-a_rueda/2, z, 1, 2.75);            // M5 cabeza botón desde atrás, al ras de la rueda
        difference() { cil_y(8, -perfil/2+a_rueda/2, y0, x, z); cil_y(5.2, -perfil/2, y0+1, x, z); }
        tuerca_y(5, x, y0+t, z);
    }
    enc_tornillos(y0+t, zp);                                             // encoder θ, M3x10
    for (x=[-13,13]) tor_y(3, 16, x, y0+t, -43.4, -1);                  // base del clamp
    for (x=[-8,8], y=[-16.3,-2.5]) translate([x, y, zb+0.63+4]) {       // clamp M3x12
        cylinder(d=5, h=3); translate([0,0,-12]) cylinder(d=3, h=12);
    }
}
module hw_tornillos_cubo() {   // relativo al eje del encoder
    ye = enc_eje + 5 - (yc - y0);
    for (p=[[ye/2,-8],[yv+7.1,-6],[yv+7.1,24]]) translate([0, yc+p[0], p[1]]) {
        translate([-12,0,0]) rotate([0,90,0]) cylinder(d=5, h=3);
        translate([-9,0,0]) rotate([0,90,0]) cylinder(d=3, h=16);
        translate([6.6,0,0]) rotate([0,90,0]) cylinder(d=5.5/cos(30), h=2.4, $fn=6);
    }
}
module hw_tornillos_fijo() {
    for (dx=[-15.5,15.5], dz=[-15.5,15.5]) tor_y(3, 8, xm+dx, yp-3, zpol+dz, -1);  // motor M3x8, cabeza hundida
    for (x=[xm+14, xm+34, xe-14, xe-34]) tor_y(5, 10, x, yp-t, 0, 1);              // a tuerca T
    enc_tornillos(yp, zpol, xe);                                                    // encoder x, M3x10
}

// ---------- Ensamble ----------
xm = -280; xe = 280;                     // centros de poleas

// ---------- Patas para la mesa ----------
// Van atornilladas a la ranura trasera del perfil (2× M5×10 + tuerca T), junto a los soportes de los extremos.
// El perfil queda a -z_mesa sobre la mesa; la cara frontal del perfil, ≥5 mm fuera del borde: el péndulo cuelga fuera.
// x local: 0 = cara del lado del soporte, +x hacia el centro. La de home lleva el final de carrera (KW10 20×10×6.4).
z_mesa = -80;
x_home = -250;                 // centro del carro al activarse el switch (= X_SWITCH_IZQ)
module pata(home=false, xp=0) {   // xp: x de la cara exterior de la pata en el ensamble
    w = 30;
    xt = x_home - 45 - xp;          // punta del botón = borde izquierdo de la placa del carro
    difference() {
        union() {
            caja(0, w, yp-9, yp, -10, 10);
            caja(0, w, yp-9, yp-3, z_mesa, -10);
            caja(0, w, yp-75, yp-3, z_mesa, z_mesa+5);
            hull() { caja(w/2-3, w/2+3, yp-75, yp-73, z_mesa, z_mesa+5); caja(w/2-3, w/2+3, yp-10, yp-9, z_mesa, -12); }
            if (home) {
                caja(0, w, yp-3, 6, z_mesa, z_mesa+6);
                caja(xt-15, w, 0, 6, z_mesa, -58);                     // viga bajo el recorrido del carro
                caja(xt-15, xt-1.5, -4, 2, z_mesa, -36);               // respaldo del switch
            }
        }
        for (x=[8, w-8]) { cil_y(5.4, yp-10, yp+1, x, 0); cil_y(9.5, yp-10, yp-4, x, 0); }
        for (x=[7, w-7]) translate([x, yp-60, z_mesa-1]) cylinder(d=4.5, h=7);   // a la mesa (o prensa)
        if (home) for (dz=[-4.75, 4.75]) hull() for (x=[xt-9, xt-5.5]) cil_y(2.4, -5, 3, x, -48+dz);  // M2 + tuerca
    }
}
module hw_switch(xt) { caja(xt-11.5, xt-1.5, 2, 8.4, -58, -38); translate([xt-1.5,5.2,-48]) rotate([0,90,0]) cylinder(d=2, h=1.5); }
xpm = -232; xpe = 226;
// ---------- Extremos en una sola pieza (placa continua + base + nervios), se imprimen con la base en la cama ----------
// Barreno horizontal (eje y) en gota: imprime sin soportes con la pieza parada
module gota_y(d, y1, y2, x, z) hull() { cil_y(d, y1, y2, x, z); cil_y(0.1, y1, y2, x, z + d/2*sqrt(2)); }
module extremo(xa, xb, xc, m5, esc) {   // xa..xb: ancho de la placa; xc: centro de la polea; m5: x de los M5; esc: x de las escuadras
    difference() {
        union() {
            caja(xa, xb, yp-t, yp, z_mesa, 10);                                   // placa
            caja(xa, xb, yp-75, yp-3, z_mesa, z_mesa+5);                          // base
            for (rx=[xc-26, xc+22]) caja(rx, rx+4, yp-t-10, yp-t, z_mesa, -10);  // nervios (bajan a la cama)
            for (g=esc) hull() { caja(g, g+5, yp-75, yp-73, z_mesa, z_mesa+5); caja(g, g+5, yp-t-11, yp-t, z_mesa, -12); }
            children();
        }
        for (x=m5) cil_y(5.4, yp-t-11, yp+1, x, 0);                                   // M5 + tuerca T al perfil
        for (x=[xa+8, xb-8, (xa+xb)/2]) translate([x, yp-60, z_mesa-1]) cylinder(d=4.5, h=7);   // a la mesa
    }
}
module soporte_motor_home() {
    xt = x_home - 45;                                   // punta del botón del switch
    difference() {
        extremo(xm-26, xpm+30, xm, [xm+14, xm+34, xpm+8, xpm+22], [xm-26, xm+30, xpm+25]) {
            caja(xpm, xpm+30, yp-3, 6, z_mesa, z_mesa+6);                       // puente bajo el perfil
            caja(xt-15, xpm+30, 0, 6, z_mesa, -58);                             // viga bajo el recorrido del carro
            caja(xt-15, xt-1.5, -4, 2, z_mesa, -36);                            // respaldo del switch
        }
        gota_y(23, yp-t-1, yp+1, xm, zpol);
        for (dx=[-15.5,15.5], dz=[-15.5,15.5]) { cil_y(3.4, yp-t-1, yp+1, xm+dx, zpol+dz); cil_y(6.2, yp-3, yp+1, xm+dx, zpol+dz); }
        for (dz=[-4.75, 4.75]) hull() for (x=[xt-9, xt-5.5]) cil_y(2.4, -5, 3, x, -48+dz);   // switch M2 + tuerca
    }
}
module soporte_encoder_pata() {   // el tensor es correr la pieza entera por el perfil
    difference() {
        extremo(xpe-30, xe+26, xe, [xe-14, xe-34, xpe-8, xpe-22], [xpe-30, xe-35, xe+21]);
        gota_y(enc_boss, yp-t-1, yp+1, xe, zpol);
        for (a=[90,210,330]) hull() for (r=[13,17]) cil_y(3.4, yp-t-1, yp+1, xe+r*cos(a), zpol+r*sin(a));
    }
}
module movil(c) {
    translate([c,0,0]) {
        carro();
        base_clamp();
        translate([0,0,zb+0.63]) clamp_correa();
        translate([0, yc, zp]) cubo();
    }
}
module fijo() {
    soporte_motor_home();
    soporte_encoder_pata();
    translate([xe, yp+0.5, zpol]) rotate([-90,0,0]) polea_gt2();
}
module hw_movil(c) {
    hw_ruedas(c);
    hw_encoder(y0, zp, c);
}
module hw_fijo() {
    hw_perfil();
    hw_motor(xm); hw_polea(xm);
    hw_correa(xm, xe);
    hw_encoder(yp-t, zpol, xe);
    hw_switch(x_home-45);
}

if (parte=="carro")             rotate([90,0,0]) translate([0,-y0,0]) carro();
if (parte=="base_clamp")        translate([0,0,48]) base_clamp();
if (parte=="clamp_correa")      clamp_correa();
if (parte=="cubo")              rotate([90,0,0]) cubo();
if (parte=="polea_gt2")         polea_gt2();
if (parte=="soporte_motor")     rotate([-90,0,0]) translate([0,-yp,0]) mirror([1,0,0]) soporte_motor();   // espejado como en fijo()
if (parte=="soporte_encoder_x") rotate([-90,0,0]) translate([0,-yp,0]) soporte_encoder_x();
if (parte=="pata")              translate([0,0,-z_mesa]) pata();
if (parte=="pata_home")         translate([0,0,-z_mesa]) pata(true, xpm);
if (parte=="soporte_encoder_pata") translate([-xe,0,-z_mesa]) soporte_encoder_pata();   // reemplaza soporte_encoder_x + pata; base en la cama
if (parte=="soporte_motor_home") translate([-xm,0,-z_mesa]) soporte_motor_home();   // reemplaza soporte_motor + pata_home; imprimir con la base en la cama
if (parte=="todo") {
    movil(0); fijo();
    %hw_movil(0); %hw_fijo();
    %hw_varilla(0, 0);
}
