# Control-Digital-Pendulo-invertido

- **[Reporte escrito (PDF)](docs/reporte/reporte.pdf)** · **[Manual y resumen para entregar (PDF, 3 págs, blanco y negro)](docs/manual/manual.pdf)** · **[Mini manual de operación (1 hoja)](docs/mini_manual/mini_manual.pdf)**
- [BOM final](docs/BOM.md) · [opciones evaluadas](docs/BOM_opciones.md)
- [Manual de ensamble](docs/ENSAMBLE.md) · [piezas impresas](cad/README.md) · [Puesta en marcha](docs/PUESTA_EN_MARCHA.md)
- [Conexiones mecánicas y eléctricas](docs/CONEXIONES.md)
- [Firmware Creality 4.2.2](firmware/README.md)
- [Dashboard por USB](dashboard/README.md)
- MATLAB/Octave: `matlab/` (identificación, diseño, simulación no lineal y resultados; generan las figuras del reporte)
- Python: `python/diseno_lqr.py` (LQR, observador, región de captura; genera `gains.h`), `python/sil.py` (simula el firmware con su propio código de control, `firmware/src/ley.c`) y `python/verificar_parametros.py`. `pip install -r python/requirements.txt`. GitHub Actions compila el firmware y corre las pruebas en cada push.
- [Historial de cambios y revisiones](docs/CAMBIOS.md)