function print_fuzzy_detail(temp, smoke, gas, p)
%PRINT_FUZZY_DETAIL  Tampilkan perhitungan fuzzy Mamdani langkah demi langkah.
%
%   print_fuzzy_detail(58, 350, 700)
%   print_fuzzy_detail(58, 350, 700, p)
%
%   Tahapan yang dicetak:
%     1) Fuzzifikasi  : derajat keanggotaan tiap himpunan
%     2) Evaluasi rule: alpha = MIN(mu suhu, mu asap, mu gas) untuk 27 rule
%     3) Agregasi     : wFlow = MAX(alpha FLOW), wBoost = MAX(alpha BOOST/B+S)
%     4) Defuzzifikasi: centroid singleton + keputusan kipas & sprinkler

if nargin < 4 || isempty(p)
    p = fuzzy_params();
end

d = fuzzy_mamdani_detail(temp, smoke, gas, p);

fprintf('\n============================================================\n');
fprintf(' PERHITUNGAN FUZZY MAMDANI\n');
fprintf(' Suhu = %.1f C | Asap MQ-2 = %.0f ppm | Gas MQ-6 = %.0f ppm\n', ...
    temp, smoke, gas);
fprintf('============================================================\n');

%% 1) Fuzzifikasi
fprintf('\n1) FUZZIFIKASI\n');
print_mf('Suhu', temp,  p.temp_aman,   p.temp_bahaya,   d.mu.temp,  d.labels.temp);
print_mf('Asap', smoke, p.smoke_rendah, p.smoke_tinggi, d.mu.smoke, d.labels.smoke);
print_mf('Gas',  gas,   p.gas_rendah,   p.gas_tinggi,   d.mu.gas,   d.labels.gas);

%% 2) Evaluasi rule
fprintf('\n2) EVALUASI RULE (alpha = MIN derajat keanggotaan)\n');
fprintf('   %-3s %-8s %-9s %-8s %-7s %-3s %s\n', ...
    'No', 'Gas', 'Suhu', 'Asap', 'alpha', '', 'Konsekuen');
for i = 1:height(d.rules)
    r = d.rules(i, :);
    if r.Aktif
        mark = '*';
    else
        mark = '';
    end
    fprintf('   %-3d %-8s %-9s %-8s %-7.3f %-3s %s\n', ...
        r.No, r.Gas{1}, r.Suhu{1}, r.Asap{1}, r.alpha, mark, r.Konsekuen{1});
end
fprintf('   (* = rule aktif, alpha > 0)\n');

%% 3) Agregasi
fprintf('\n3) AGREGASI (MAX per konsekuen)\n');
fprintf('   wFlow  = MAX(alpha rule FLOW)              = %.3f\n', d.wFlow);
fprintf('   wBoost = MAX(alpha rule BOOST / B+S)       = %.3f\n', d.wBoost);
if d.sprinkler
    sprTxt = 'NYALA';
else
    sprTxt = 'mati';
end
fprintf('   Sprinkler = %s (ada rule B+S dengan alpha > 0)\n', sprTxt);

%% 4) Defuzzifikasi
fprintf('\n4) DEFUZZIFIKASI\n');
fprintf('   Output singleton: FLOW = 1, BOOST = 2\n');
if d.wFlow + d.wBoost > 0
    fprintf('   centroid = (1*wFlow + 2*wBoost) / (wFlow + wBoost)\n');
    fprintf('            = (1*%.3f + 2*%.3f) / (%.3f + %.3f)\n', ...
        d.wFlow, d.wBoost, d.wFlow, d.wBoost);
    fprintf('            = %.3f\n', d.crisp);
    if d.crisp > 1.5
        crispFan = 'BOOST';
    else
        crispFan = 'FLOW';
    end
else
    fprintf('   Tidak ada rule aktif -> centroid = 0\n');
    crispFan = 'OFF';
end
fprintf('   Aturan: BOOST jika wBoost > wFlow; FLOW jika wFlow > 0; selain itu OFF.\n');
fprintf('   Centroid %.3f -> %s\n', d.crisp, crispFan);

if strcmpi(d.fan, 'off') && ~strcmpi(crispFan, 'OFF')
    fprintf('   Catatan: mode idle = ''off'' mematikan kipas walau rule FLOW aktif.\n');
end

fprintf('\n   KEPUTUSAN AKHIR\n');
fprintf('     Kipas     = %s\n', upper(d.fan));
fprintf('     Sprinkler = %s\n', sprTxt);
fprintf('============================================================\n');
end

% ------------------------------------------------------------------------
function print_mf(name, x, L, H, mu, lab)
M  = (L + H) / 2;
dd = (H - L) / 4;
fprintf('   %-5s x = %8.2f | L = %7.2f  H = %7.2f  M = %7.2f  d = %6.2f\n', ...
    name, x, L, H, M, dd);
fprintf('         mu: %s = %.3f | %s = %.3f | %s = %.3f\n', ...
    lab{1}, mu(1), lab{2}, mu(2), lab{3}, mu(3));
end
