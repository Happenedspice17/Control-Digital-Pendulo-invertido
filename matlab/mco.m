function [c, se, r2] = mco(X, y)
% Mínimos cuadrados ordinarios: coeficientes, error estándar y R^2
c  = X\y;
r  = y - X*c;
s2 = (r.'*r)/(numel(y) - size(X,2));
se = sqrt(diag(s2*inv(X.'*X)));
r2 = 1 - var(r)/var(y);
end
