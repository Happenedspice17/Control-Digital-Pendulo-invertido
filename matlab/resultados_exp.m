%% Resultados experimentales medidos en la placa (data/*.csv, 50 Hz)
clear; clc; close all;
aqui = fileparts(mfilename('fullpath'));
datos  = fullfile(aqui, '..', 'data');
figdir = fullfile(aqui, '..', 'docs', 'reporte', 'fig');

figure('visible', 'off', 'Position', [0 0 900 620]);
for i = 1:3
    d = csvread(fullfile(datos, sprintf('swingup_%d.csv', i)), 1, 0);
    t = d(:,1)/1000;
    subplot(2,2,1); hold on; plot(t, abs(d(:,4)));
    subplot(2,2,3); hold on; plot(t, 1000*d(:,2));
end
subplot(2,2,1); ylabel('|\theta| [°] (0 = arriba)'); grid on; title('Swing-up, 3 corridas');
legend('1', '2', '3', 'Location', 'northeast');
subplot(2,2,3); ylabel('x [mm]'); xlabel('t [s]'); grid on;

d = csvread(fullfile(datos, 'balance_pid_fc1.5.csv'), 1, 0);
t = (d(:,1) - d(1,1))/1000;
subplot(2,2,2); plot(t, d(:,4)*180/pi); ylabel('\theta [°]'); grid on;
title('Balanceo tras el swing-up (PID + FC)');
subplot(2,2,4); plot(t, 1000*d(:,2)); ylabel('x [mm]'); xlabel('t [s]'); grid on;
fprintf('Balanceo PID+FC: |theta| máx = %.2f°, theta rms = %.2f°, x p-p = %.1f mm, |a| máx = %.1f m/s^2\n', ...
        max(abs(d(:,4)))*180/pi, sqrt(mean(d(:,4).^2))*180/pi, 1000*(max(d(:,2)) - min(d(:,2))), max(abs(d(:,6))));
d = csvread(fullfile(datos, 'balance_lqr_sin_fc.csv'), 1, 0);
fprintf('Balanceo LQR sin FC: |theta| máx = %.2f°, theta rms = %.2f°, x p-p = %.1f mm, duración = %.1f s\n', ...
        max(abs(d(:,4)))*180/pi, sqrt(mean(d(:,4).^2))*180/pi, 1000*(max(d(:,2)) - min(d(:,2))), (d(end,1) - d(1,1))/1000);
print('-dpng', '-r200', fullfile(figdir, 'experimental.png'));
