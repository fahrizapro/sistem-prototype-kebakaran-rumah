function d = fuzzy_mamdani_detail(temp, smoke, gas, p)
%FUZZY_MAMDANI_DETAIL  Seluruh hasil antara perhitungan fuzzy Mamdani.
%
%   d = fuzzy_mamdani_detail(temp, smoke, gas)
%   d = fuzzy_mamdani_detail(temp, smoke, gas, p)
%
%   Struktur keluaran:
%     d.input      : struct .temp .smoke .gas
%     d.p          : parameter fuzzy yang dipakai
%     d.mu         : struct .temp .smoke .gas (masing-masing 1x3)
%     d.labels     : nama himpunan & konsekuen
%     d.rules      : table 27 baris
%                    No, Gas, Suhu, Asap, alpha, Aktif, Konsekuen
%     d.active     : subset d.rules yang alpha > 0
%     d.wFlow      : hasil agregasi MAX rule FLOW
%     d.wBoost     : hasil agregasi MAX rule BOOST / BOOST+sprinkler
%     d.sprinkler  : true bila ada rule B+S dengan alpha > 0
%     d.fan        : 'off' | 'flow' | 'boost'
%     d.crisp      : centroid singleton FLOW=1, BOOST=2
%
%   Contoh:
%     d = fuzzy_mamdani_detail(58, 350, 700);
%     disp(d.rules)
%     disp(d.active)

if nargin < 4 || isempty(p)
    p = fuzzy_params();
end

[R, labels] = fuzzy_rules();

muT = mq_membership(temp,  p.temp_aman,   p.temp_bahaya);
muS = mq_membership(smoke, p.smoke_rendah, p.smoke_tinggi);
muG = mq_membership(gas,   p.gas_rendah,   p.gas_tinggi);

n = 27;
ruleNo    = (1:n)';
ruleGas   = zeros(n, 1);
ruleTemp  = zeros(n, 1);
ruleSmoke = zeros(n, 1);
ruleAlpha = zeros(n, 1);
ruleCons  = cell(n, 1);
gasCol    = cell(n, 1);
tempCol   = cell(n, 1);
smokeCol  = cell(n, 1);

k = 0;
wFlow = 0;
wBoost = 0;
sprinkler = false;

for g = 1:3
    for t = 1:3
        for s = 1:3
            k = k + 1;
            ruleGas(k)   = g;
            ruleTemp(k)  = t;
            ruleSmoke(k) = s;
            gasCol{k}    = labels.gas{g};
            tempCol{k}   = labels.temp{t};
            smokeCol{k}  = labels.smoke{s};

            c = R(t,s,g);
            ruleCons{k} = labels.cons{find('FBS' == c, 1)};

            a = min([muT(t), muS(s), muG(g)]);
            ruleAlpha(k) = a;

            if a > 0
                if c == 'F'
                    wFlow = max(wFlow, a);
                else
                    wBoost = max(wBoost, a);
                    if c == 'S'
                        sprinkler = true;
                    end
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

if wFlow + wBoost > 0
    crisp = (1 * wFlow + 2 * wBoost) / (wFlow + wBoost);
else
    crisp = 0;
end

T = table(ruleNo, gasCol, tempCol, smokeCol, ruleAlpha, ruleAlpha > 0, ruleCons, ...
    'VariableNames', {'No', 'Gas', 'Suhu', 'Asap', 'alpha', 'Aktif', 'Konsekuen'});

d = struct();
d.input = struct('temp', temp, 'smoke', smoke, 'gas', gas);
d.p = p;
d.mu = struct('temp', muT, 'smoke', muS, 'gas', muG);
d.labels = labels;
d.rules = T;
d.active = T(T.Aktif, :);
d.wFlow = wFlow;
d.wBoost = wBoost;
d.sprinkler = sprinkler;
d.fan = fan;
d.crisp = crisp;
end
