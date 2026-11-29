function [pp, T] = ciclo(t, x)
% Amplitud pico a pico y periodo de una oscilación sostenida
x  = x - mean(x);
pp = max(x) - min(x);
z  = find(x(1:end-1) < 0 & x(2:end) >= 0);
T  = mean(diff(t(z)));
end
