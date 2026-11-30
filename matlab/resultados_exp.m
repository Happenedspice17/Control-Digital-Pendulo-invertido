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

%% Carro nuevo (recorrido 388 mm, A_MAX 10, feedforward): log crudo del monitor serie
f = fopen(fullfile(datos, 'device-monitor-261129-181032.log'));  d = [];
while true
    l = fgetl(f);  if ~ischar(l), break; end
    c = sscanf(l, '%f,%f,%f,%f,%f,%f,%f,%f,%f');  % t_ms,x,v,theta,omega,a,x_ref,estado,dpasos_mm
    if numel(c) == 9, d(end+1,:) = c.'; end %#ok<AGROW>
end
fclose(f);
t = d(:,1)/1000;  est = d(:,8);
ini = find(est(2:end) == 5 & est(1:end-1) ~= 5) + 1;      % arranques del swing-up (estado SUBIR)
figure('visible', 'off', 'Position', [0 0 900 620]);
estilos = {'k-', 'k--', 'k-.', 'k:'};
for i = 1:numel(ini)
    k = ini(i):ini(i) + 200;  k = k(k <= numel(t));
    fin = ini(i) - 1 + find(est(ini(i):end) ~= 5, 1);
    fprintf('Swing-up %d: %.2f s, x en [%.0f, %.0f] mm\n', i, t(fin) - t(ini(i)), 1000*min(d(ini(i):fin,2)), 1000*max(d(ini(i):fin,2)));
    subplot(2,2,1); hold on; plot(t(k) - t(ini(i)), abs(d(k,4))*180/pi, estilos{i});
    subplot(2,2,3); hold on; plot(t(k) - t(ini(i)), 1000*d(k,2), estilos{i});
end
subplot(2,2,1); ylabel('|\theta| [°]'); grid on; xlim([0 4]); title('Swing-up, carro nuevo (4 de 4)');
subplot(2,2,3); ylabel('x [mm]'); xlabel('t [s]'); grid on; xlim([0 4]);
b = find(est == 3 & t > t(ini(end)));                       % último balanceo: onda cuadrada con feedforward
on = b(abs(d(b,7)) > 0.03);  k = on(1):on(1) + 1500;
subplot(2,2,2); plot(t(k) - t(k(1)), d(k,4)*180/pi, 'k'); ylabel('\theta [°]'); grid on;
title('Onda cuadrada \pm40 mm con feedforward');
subplot(2,2,4); hold on; plot(t(k) - t(k(1)), 1000*d(k,2), 'k'); plot(t(k) - t(k(1)), 1000*d(k,7), '--', 'Color', [0.5 0.5 0.5]);
ylabel('x [mm]'); xlabel('t [s]'); grid on; legend('x', 'x_{ref}', 'Location', 'southeast');
fprintf('Balanceo carro nuevo: %.1f s seguidos, theta rms = %.2f°, |a| máx = %.1f m/s^2, |pasos - encoder| máx = %.1f mm\n', ...
        t(b(end)) - t(b(1)), sqrt(mean(d(b,4).^2))*180/pi, max(abs(d(b,6))), max(abs(d(b,9))));
fprintf('Onda cuadrada: error |x - x_ref| rms = %.1f mm\n', 1000*sqrt(mean((d(on,2) - d(on,7)).^2)));
print('-dpng', '-r200', fullfile(figdir, 'experimental_nuevo.png'));
