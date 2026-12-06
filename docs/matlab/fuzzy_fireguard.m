function [fan, wFlow, wBoost, sprinkler, mu, crisp] = fuzzy_fireguard(temp, smoke, gas, p)
%FUZZY_FIREGUARD  Mesin fuzzy Mamdani kipas & sprinkler (identik firmware).
%
%   [fan, wFlow, wBoost, sprinkler, mu] = fuzzy_fireguard(temp, smoke, gas)
%   [fan, wFlow, wBoost, sprinkler, mu, crisp] = fuzzy_fireguard(temp, smoke, gas, p)
%
%   Masukan:
%     temp  : suhu (degC)
%     smoke : asap MQ-2 (ppm)
%     gas   : gas MQ-6 (ppm)
%     p     : struct parameter (opsional), lihat fuzzy_params()
%
%   Keluaran:
%     fan       : 'off' | 'flow' | 'boost'
%     wFlow     : bobot agregasi FLOW  (0..1)
%     wBoost    : bobot agregasi BOOST (0..1)
%     sprinkler : true / false
%     mu        : struct .temp/.smoke/.gas, masing-masing 1x3
%                 [rendah sedang tinggi]
%     crisp     : centroid singletons FLOW=1, BOOST=2 (0 jika tidak ada rule)
%
%   Contoh:
%     [fan,wF,wB,spr] = fuzzy_fireguard(30, 300, 400)    % fan = 'flow'
%     [fan,wF,wB,spr] = fuzzy_fireguard(65, 1200, 4000)  % fan = 'boost', spr = true
%
%   Rumus dan rule base sama persis dengan:
%     src/lib/db.ts   -> evalFuzzy()
%     firmware/fireguard_esp32/fireguard_esp32.ino -> evalFuzzy()
%
%   Catatan: dengan fan_idle_mode = 'flow' (default), kipas tidak pernah
%   'off' karena setiap rule pasti menghasilkan FLOW atau BOOST.

if nargin < 4 || isempty(p)
    p = fuzzy_params();
end

muT = mq_membership(temp,  p.temp_aman,  p.temp_bahaya);
muS = mq_membership(smoke, p.smoke_rendah, p.smoke_tinggi);
muG = mq_membership(gas,   p.gas_rendah,  p.gas_tinggi);

[R, ~] = fuzzy_rules();

wFlow     = 0;
wBoost    = 0;
sprinkler = false;

for g = 1:3
    for t = 1:3
        for s = 1:3
            w = min([muT(t), muS(s), muG(g)]);   % MIN antar-input (AND)
            if w <= 0
                continue;
            end
            switch R(t,s,g)
                case 'F'
                    wFlow = max(wFlow, w);       % MAX antar-rule (agregasi)
                case {'B','S'}
                    wBoost = max(wBoost, w);
                    if R(t,s,g) == 'S'
                        sprinkler = true;
                    end
            end
        end
    end
end

if wBoost > wFlow
    fan = 'boost';
elseif strcmpi(p.fan_idle_mode, 'flow') && wFlow > 0
    fan = 'flow';
else
    fan = 'off';
end

% Centroid pada output singleton FLOW=1, BOOST=2.
% Nilai ini ekuivalen dengan argmax di atas:
%   crisp > 1.5  <=>  wBoost > wFlow
if wFlow + wBoost > 0
    crisp = (1 * wFlow + 2 * wBoost) / (wFlow + wBoost);
else
    crisp = 0;
end

mu = struct('temp', muT, 'smoke', muS, 'gas', muG);
end
