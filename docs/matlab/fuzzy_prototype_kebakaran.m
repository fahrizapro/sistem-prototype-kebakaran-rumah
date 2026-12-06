%% FUZZY_PROTOTYPE_KEBAKARAN
%  Simulasi Fuzzy Mamdani sederhana — Sistem Prototype Kebakaran Rumah.
%
%  Jalankan:
%     fuzzy_prototype_kebakaran
%
%  Isi:
%     1) Parameter dan input
%     2) Fungsi keanggotaan (1 figure)
%     3) Perhitungan 27 rule
%     4) Agregasi
%     5) Defuzzifikasi
%     6) Hasil
%
%  Tidak memerlukan Fuzzy Logic Toolbox.

clear; clc; close all;

%% 1) PARAMETER ---------------------------------------------------------
% Batas himpunan (bisa diubah)
temp_aman    = 35;    % <= 35 C     : AMAN
temp_bahaya  = 55;    % >= 55 C     : BAHAYA
smoke_rendah = 400;   % <= 400 ppm  : RENDAH
smoke_tinggi = 600;   % >= 600 ppm  : TINGGI
gas_rendah   = 500;   % <= 500 ppm  : RENDAH
gas_tinggi   = 2000;  % >= 2000 ppm : TINGGI
fan_idle_flow = true; % true = kipas FLOW saat idle

%% 2) INPUT YANG DIHITUNG -----------------------------------------------
temp  = 28;    % suhu (C)
smoke = 35;   % asap MQ-2 (ppm)
gas   = 70;   % gas MQ-6 (ppm)

%% 3) FUNGSI KEANGGOTAAN ------------------------------------------------
muT = mf3(temp,  temp_aman,  temp_bahaya);    % [AMAN WASPADA BAHAYA]
muS = mf3(smoke, smoke_rendah, smoke_tinggi); % [RENDAH SEDANG TINGGI]
muG = mf3(gas,   gas_rendah,  gas_tinggi);    % [RENDAH SEDANG TINGGI]

fprintf('\n============================================\n');
fprintf(' FUZZY MAMDANI SEDERHANA\n');
fprintf(' Suhu = %.1f C | Asap = %.0f ppm | Gas = %.0f ppm\n', temp, smoke, gas);
fprintf('============================================\n');

fprintf('\n1) FUNGSI KEANGGOTAAN\n');
fprintf('   Suhu : AMAN=%.3f  WASPADA=%.3f  BAHAYA=%.3f\n', muT(1), muT(2), muT(3));
fprintf('   Asap : RENDAH=%.3f  SEDANG=%.3f  TINGGI=%.3f\n', muS(1), muS(2), muS(3));
fprintf('   Gas  : RENDAH=%.3f  SEDANG=%.3f  TINGGI=%.3f\n', muG(1), muG(2), muG(3));

% Satu figure: kurva fungsi keanggotaan
figure('Name', 'Fungsi Keanggotaan', 'Color', 'w');

subplot(3,1,1);
x = linspace(0, 100, 401);
M = zeros(401, 3);
for i = 1:401
    M(i,:) = mf3(x(i), temp_aman, temp_bahaya);
end
plot(x, M(:,1), 'g', x, M(:,2), 'm', x, M(:,3), 'r', 'LineWidth', 1.5);
hold on;
plot([temp temp], [0 1], 'k--', 'LineWidth', 1);
hold off;
grid on; xlim([0 100]); ylim([0 1.05]);
title('Suhu (C)'); ylabel('\mu');
legend('AMAN', 'WASPADA', 'BAHAYA', 'Input', 'Location', 'best');

subplot(3,1,2);
x = linspace(0, 1200, 401);
M = zeros(401, 3);
for i = 1:401
    M(i,:) = mf3(x(i), smoke_rendah, smoke_tinggi);
end
plot(x, M(:,1), 'g', x, M(:,2), 'm', x, M(:,3), 'r', 'LineWidth', 1.5);
hold on;
plot([smoke smoke], [0 1], 'k--', 'LineWidth', 1);
hold off;
grid on; xlim([0 1200]); ylim([0 1.05]);
title('Asap MQ-2 (ppm)'); ylabel('\mu');
legend('RENDAH', 'SEDANG', 'TINGGI', 'Input', 'Location', 'best');

subplot(3,1,3);
x = linspace(0, 3000, 401);
M = zeros(401, 3);
for i = 1:401
    M(i,:) = mf3(x(i), gas_rendah, gas_tinggi);
end
plot(x, M(:,1), 'g', x, M(:,2), 'm', x, M(:,3), 'r', 'LineWidth', 1.5);
hold on;
plot([gas gas], [0 1], 'k--', 'LineWidth', 1);
hold off;
grid on; xlim([0 3000]); ylim([0 1.05]);
title('Gas MQ-6 (ppm)'); ylabel('\mu'); xlabel('konsentrasi');
legend('RENDAH', 'SEDANG', 'TINGGI', 'Input', 'Location', 'best');

%% 4) RULE BASE ---------------------------------------------------------
% R(suhu, asap, gas):
%   1 = FLOW, 2 = BOOST, 3 = BOOST + SPRINKLER
R = zeros(3, 3, 3);
R(:,:,1) = [1 1 2; 1 1 2; 2 2 3];  % gas RENDAH
R(:,:,2) = [1 2 2; 2 2 2; 3 3 3];  % gas SEDANG
R(:,:,3) = [2 2 2; 2 2 2; 3 3 3];  % gas TINGGI

namaSuhu = {'AMAN', 'WASPADA', 'BAHAYA'};
namaAsap = {'RENDAH', 'SEDANG', 'TINGGI'};
namaGas  = {'RENDAH', 'SEDANG', 'TINGGI'};
namaOut  = {'FLOW', 'BOOST', 'BOOST+SPR'};

%% 5) PERHITUNGAN 27 RULE -----------------------------------------------
fprintf('\n2) PERHITUNGAN 27 RULE (alpha = MIN)\n');
fprintf('   No  Suhu      Asap     Gas      alpha  Konsekuen\n');
fprintf('   --------------------------------------------------\n');

wFlow = 0;
wBoost = 0;
sprinkler = false;
no = 0;

for g = 1:3
    for t = 1:3
        for s = 1:3
            no = no + 1;
            alpha = min([muT(t), muS(s), muG(g)]);
            c = R(t, s, g);
            fprintf('   %2d  %-9s %-8s %-8s %.3f  %s\n', ...
                no, namaSuhu{t}, namaAsap{s}, namaGas{g}, alpha, namaOut{c});

            if alpha > 0
                if c == 1
                    wFlow = max(wFlow, alpha);
                else
                    wBoost = max(wBoost, alpha);
                    if c == 3
                        sprinkler = true;
                    end
                end
            end
        end
    end
end

%% 6) AGREGASI ----------------------------------------------------------
fprintf('\n3) AGREGASI\n');
fprintf('   wFlow  = %.3f\n', wFlow);
fprintf('   wBoost = %.3f\n', wBoost);

%% 7) DEFUZZIFIKASI -----------------------------------------------------
fprintf('\n4) DEFUZZIFIKASI\n');
fprintf('   Output singleton: FLOW = 1, BOOST = 2\n');
if wFlow + wBoost > 0
    crisp = (1 * wFlow + 2 * wBoost) / (wFlow + wBoost);
    fprintf('   crisp = (1*%.3f + 2*%.3f) / (%.3f + %.3f)\n', ...
        wFlow, wBoost, wFlow, wBoost);
    fprintf('         = %.3f\n', crisp);
else
    crisp = 0;
    fprintf('   Tidak ada rule aktif -> crisp = 0\n');
end

%% 8) HASIL -------------------------------------------------------------
if wBoost > wFlow
    kipas = 'BOOST';
elseif fan_idle_flow && wFlow > 0
    kipas = 'FLOW';
else
    kipas = 'OFF';
end

if sprinkler
    spr = 'NYALA';
else
    spr = 'mati';
end

fprintf('\n5) HASIL\n');
fprintf('   Kipas     = %s\n', kipas);
fprintf('   Sprinkler = %s\n', spr);

fprintf('\n   Ringkasan:\n');
fprintf('   %-6s %-6s %-6s %-8s %-8s %-8s %-6s %s\n', ...
    'Suhu', 'Asap', 'Gas', 'wFlow', 'wBoost', 'crisp', 'Kipas', 'Sprinkler');
fprintf('   %-6.0f %-6.0f %-6.0f %-8.3f %-8.3f %-8.3f %-6s %s\n', ...
    temp, smoke, gas, wFlow, wBoost, crisp, kipas, spr);

%% FUNGSI LOKAL ---------------------------------------------------------
function mu = mf3(x, L, H)
%MF3  Tiga fungsi keanggotaan dari dua batas L dan H.
%     mu = [rendah sedang tinggi]
%
%     rendah : 1 sampai L, turun ke 0 di L + d
%     sedang : segitiga L -> M -> H
%     tinggi : 0 sampai H - d, naik ke 1 di H
%     dengan M = (L+H)/2 dan d = (H-L)/4

safeL = min(L, H - 1);
safeH = max(H, safeL + 1);
M = (safeL + safeH) / 2;
d = (safeH - safeL) / 4;

if x <= safeL
    low = 1;
elseif x < safeL + d
    low = (safeL + d - x) / d;
else
    low = 0;
end

if x <= safeL || x >= safeH
    mid = 0;
elseif x < M
    mid = (x - safeL) / (M - safeL);
else
    mid = (safeH - x) / (safeH - M);
end

if x < safeH - d
    high = 0;
elseif x < safeH
    high = (x - safeH + d) / d;
else
    high = 1;
end

mu = [low, mid, high];
end
