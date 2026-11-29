function d = cdif(y, t)
% Derivada por diferencias centrales (extremos hacia adelante/atrás)
d = zeros(size(y));
d(2:end-1) = (y(3:end) - y(1:end-2))./(t(3:end) - t(1:end-2));
d(1) = (y(2) - y(1))/(t(2) - t(1));  d(end) = (y(end) - y(end-1))/(t(end) - t(end-1));
end
