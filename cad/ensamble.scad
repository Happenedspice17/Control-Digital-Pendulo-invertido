// Vistas del manual de ensamble (docs/img/ensamble/pasoNN.png). Generar con cad/vistas.sh
include <pendulo.scad>
parte = "";
paso = 9;

c_imp = "BurlyWood"; c_new = "DarkOrange"; c_enc = "RoyalBlue"; c_met = "Silver"; c_neg = "DimGray";

if (paso == 1) {                                     // encoder θ en el carro
    color(c_imp) carro();
    color(c_enc) hw_encoder(y0, zp);
    color(c_new) enc_tornillos(y0+t, zp);
}
if (paso == 2) {                                     // ruedas
    color(c_imp) carro(); color(c_enc) hw_encoder(y0, zp);
    color(c_neg) hw_ruedas();
    color(c_new) hw_tornillos_carro_ruedas();
}
if (paso == 3) {                                     // base del clamp
    color(c_imp) carro(); color(c_enc) hw_encoder(y0, zp); color(c_neg) hw_ruedas();
    color(c_new) base_clamp();
}
if (paso == 4) {                                     // motor + soporte con base y switch
    color(c_imp) soporte_motor_home();
    color(c_neg) hw_motor(xm); color(c_met) hw_polea(xm);
    color(c_neg) hw_switch(x_home-45);
    color(c_new) for (dx=[-15.5,15.5], dz=[-15.5,15.5]) tor_y(3, 8, xm+dx, yp-3, zpol+dz, -1);
}
if (paso == 5) {                                     // encoder x = polea loca
    color(c_imp) soporte_encoder_pata();
    color(c_enc) hw_encoder(yp-t, zpol, xe);
    color(c_new) translate([xe, yp+0.5, zpol]) rotate([-90,0,0]) polea_gt2();
}
if (paso == 6) {                                     // correa prensada
    color(c_imp) { carro(); base_clamp(); }
    color(c_enc) hw_encoder(y0, zp); color(c_neg) hw_ruedas();
    color(c_neg) caja(-60, 60, yb-3, yb+3, zb-0.6, zb+0.6);
    color(c_new) translate([0,0,zb+0.63]) clamp_correa();
}
if (paso == 7) {                                     // todo en el perfil
    color(c_met) hw_perfil();
    color(c_imp) { movil(0); }
    color(c_new) { soporte_motor_home(); soporte_encoder_pata(); }
    color(c_enc) { hw_encoder(y0, zp); hw_encoder(yp-t, zpol, xe); }
    color(c_neg) { hw_ruedas(); hw_motor(xm); hw_correa(xm, xe); hw_switch(x_home-45); }
    color(c_met) { hw_polea(xm); translate([xe, yp+0.5, zpol]) rotate([-90,0,0]) polea_gt2(); }
}
if (paso == 8) {                                     // cubo y varilla
    color(c_imp) carro(); color(c_enc) hw_encoder(y0, zp); color(c_neg) hw_ruedas();
    color(c_new) translate([0, yc, zp]) cubo();
    color(c_met) hw_varilla(0, 0);
}
if (paso == 9) {                                     // ensamble completo
    color(c_met) hw_perfil();
    color(c_imp) { movil(0); fijo(); }
    color(c_enc) { hw_encoder(y0, zp); hw_encoder(yp-t, zpol, xe); }
    color(c_neg) { hw_ruedas(); hw_motor(xm); hw_correa(xm, xe); hw_switch(x_home-45); }
    color(c_met) { hw_polea(xm); hw_varilla(0, 0); }
}

module hw_tornillos_carro_ruedas() for (x=[-30,30], z=[-zr,zr]) {
    tor_y(5, l_m5, x, -perfil/2-a_rueda/2, z, 1, 2.75);
    tuerca_y(5, x, y0+t, z);
}
