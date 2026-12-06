function [fan, wFlow, wBoost, sprinkler, mu] = fuzzy_fireguard(temp, smoke, gas, p)
%FUZZY_FIREGUARD  Mesin fuzzy Mamdani kipas & sprinkler (identik firmware).
%
%   [fan, wFlow, wBoost, sprinkler, mu] = fuzzy_fireguard(temp, smoke, gas)
%   [fan, wFlow, wBoost, sprinkler, mu] = fuzzy_fireguard(temp, smoke, gas, p)
%
%   Masukan:
%     temp  : suhu (degC)
%     smoke : asap MQ-2 (ppm)
%     gas   : gas MQ-6 (ppm)
%     p     : struct parameter (opsional):
%             temp_aman, temp_bahaya, smoke_rendah, smoke_tinggi,
%             gas_rendah, gas_tinggi, fan_idle_mode ('flow' atau 'off')
%
%   Keluaran:
%     fan       : 'off' | 'flow' | 'boost'
%     wFlow     : bobot agregasi FLOW  (0..1)
%     wBoost    : bobot agregasi BOOST (0..1)
%     sprinkler : true / false
%     mu        : struct .temp/.smoke/.gas, masing-masing 1x3
%                 [rendah sedang tinggi]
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
    p = default_params();
end

muT = mq_membership(temp,  p.temp_aman,  p.temp_bahaya);
muS = mq_membership(smoke, p.smoke_rendah, p.smoke_tinggi);
muG = mq_membership(gas,   p.gas_rendah,  p.gas_tinggi);

% Rule base: R(baris = suhu, kolom = asap, halaman = gas)
%   F = FLOW, B = BOOST, S = BOOST + sprinkler
R = repmat('F', 3, 3, 3);
R(:,:,1) = ['FFB'; 'FFB'; 'BBS'];   % gas RENDAH
R(:,:,2) = ['FBB'; 'BBB'; 'SSS'];   % gas SEDANG
R(:,:,3) = ['BBB'; 'BBB'; 'SSS'];   % gas TINGGI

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

mu = struct('temp', muT, 'smoke', muS, 'gas', muG);
end

% ------------------------------------------------------------------------
function p = default_params()
%DEFAULT_PARAMS  Nilai default, sama dengan DEFAULT_SETTINGS di web.
p = struct( ...
    'temp_aman',    35, ...
    'temp_bahaya',  55, ...
    'smoke_rendah', 400, ...
    'smoke_tinggi', 600, ...
    'gas_rendah',   500, ...
    'gas_tinggi',   2000, ...
    'fan_idle_mode', 'flow');
end
