function m = metricas(t, y, yf)
% Métricas de una respuesta escalón: m = [ts(2%) Mp(%) subimpulso(%) tr(10-90%)]
if nargin < 3, yf = y(end); end
e  = abs(y - yf) > 0.02*abs(yf);
k  = find(e, 1, 'last');
ts = 0;  if ~isempty(k), ts = t(min(k+1, numel(t))); end
Mp = max(0, (max(y*sign(yf)) - abs(yf))/abs(yf)*100);
Us = max(0, -min(y*sign(yf))/abs(yf)*100);
t10 = t(find(y*sign(yf) >= 0.1*abs(yf), 1));
t90 = t(find(y*sign(yf) >= 0.9*abs(yf), 1));
m = [ts Mp Us t90-t10];
end
