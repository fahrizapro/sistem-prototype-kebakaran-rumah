%% DEMO_FUZZY_FIREGUARD
%  Simulasi & visualisasi fuzzy kipas/sprinkler
%  Sistem Prototype Kebakaran Rumah (identik dengan firmware ESP32).
%
%  Jalankan di MATLAB:
%     cd docs/matlab
%     demo_fuzzy_fireguard
%
%  Tidak memerlukan Fuzzy Logic Toolbox.

clear; clc; close all;

P = fuzzy_params();

%% 1) Contoh keputusan pada beberapa kondisi ---------------------------------
fprintf('\n=== 1. Contoh keputusan ===\n');
fprintf('%-18s %6s %7s %7s %7s %7s %-6s %s\n', ...
    'Kondisi', 'Suhu', 'Asap', 'Gas', 'wFlow', 'wBoost', 'Kipas', 'Sprinkler');

kasus = { ...
    'udara bersih',   30,   300,   400; ...
    'asap sedang',    32,   550,   600; ...
    'gas LPG tinggi', 33,   400,  2600; ...
    'suhu tinggi',    58,   350,   700; ...
    'kebakaran',      65,  1200,  4000 };

for i = 1:size(kasus,1)
    [fan, wF, wB, spr] = fuzzy_fireguard(kasus{i,2}, kasus{i,3}, kasus{i,4}, P);
    if spr
        sprTxt = 'NYALA';
    else
        sprTxt = 'mati';
    end
    fprintf('%-18s %6.0f %7.0f %7.0f %7.2f %7.2f %-6s %s\n', ...
        kasus{i,1}, kasus{i,2}, kasus{i,3}, kasus{i,4}, wF, wB, fan, sprTxt);
end

%% 2) Tabel 27 rule (diuji tepat di puncak tiap himpunan) -------------------
fprintf('\n=== 2. Tabel 27 rule ===\n');
tp = [30 45 60];          % puncak AMAN / WASPADA / BAHAYA
sp = [300 500 700];       % puncak RENDAH / SEDANG / TINGGI (asap)
gp = [300 1250 2500];     % puncak RENDAH / SEDANG / TINGGI (gas)
tn = {'AMAN', 'WASPADA', 'BAHAYA'};
gn = {'RENDAH', 'SEDANG', 'TINGGI'};

fprintf('%-9s %-8s %-12s %-12s %-12s\n', ...
    'Suhu', 'Gas', 'Asap RENDAH', 'Asap SEDANG', 'Asap TINGGI');
for t = 1:3
    for g = 1:3
        row = cell(1,3);
        for s = 1:3
            [fan, ~, ~, spr] = fuzzy_fireguard(tp(t), sp(s), gp(g), P);
            if strcmp(fan, 'boost') && spr
                row{s} = 'B+S';
            elseif strcmp(fan, 'boost')
                row{s} = 'B';
            elseif strcmp(fan, 'flow')
                row{s} = 'F';
            else
                row{s} = 'OFF';
            end
        end
        fprintf('%-9s %-8s %-12s %-12s %-12s\n', ...
            tn{t}, gn{g}, row{1}, row{2}, row{3});
    end
end

%% 3) Kurva fungsi keanggotaan ---------------------------------------------
t = linspace(0, 100, 401);
s = linspace(0, 1200, 401);
g = linspace(0, 3000, 401);

MT = zeros(numel(t), 3);
MS = zeros(numel(s), 3);
MG = zeros(numel(g), 3);
for i = 1:numel(t), MT(i,:) = mq_membership(t(i), P.temp_aman,  P.temp_bahaya);  end
for i = 1:numel(s), MS(i,:) = mq_membership(s(i), P.smoke_rendah, P.smoke_tinggi); end
for i = 1:numel(g), MG(i,:) = mq_membership(g(i), P.gas_rendah,  P.gas_tinggi);  end

figure('Name', 'Fungsi keanggotaan', 'Color', 'w');
subplot(3,1,1);
plot(t, MT(:,1), 'g-', t, MT(:,2), 'm-', t, MT(:,3), 'r-', 'LineWidth', 1.6);
grid on; xlim([0 100]); ylim([0 1.05]);
title('Suhu (degC)'); ylabel('\mu'); legend('AMAN','WASPADA','BAHAYA','Location','best');

subplot(3,1,2);
plot(s, MS(:,1), 'g-', s, MS(:,2), 'm-', s, MS(:,3), 'r-', 'LineWidth', 1.6);
grid on; xlim([0 1200]); ylim([0 1.05]);
title('Asap MQ-2 (ppm)'); ylabel('\mu'); legend('RENDAH','SEDANG','TINGGI','Location','best');

subplot(3,1,3);
plot(g, MG(:,1), 'g-', g, MG(:,2), 'm-', g, MG(:,3), 'r-', 'LineWidth', 1.6);
grid on; xlim([0 3000]); ylim([0 1.05]);
title('Gas MQ-6 (ppm)'); ylabel('\mu'); xlabel('konsentrasi');
legend('RENDAH','SEDANG','TINGGI','Location','best');

%% 4) Peta keputusan: suhu vs gas pada 3 tingkat asap -----------------------
tempVec  = 20:1:80;
gasVec   = 0:50:3000;
smokeFix = [300 550 800];

figure('Name', 'Peta keputusan', 'Color', 'w');
for k = 1:numel(smokeFix)
    MODE = zeros(numel(gasVec), numel(tempVec));   % 0=OFF 1=FLOW 2=BOOST
    for i = 1:numel(gasVec)
        for j = 1:numel(tempVec)
            [fan, ~, ~, ~] = fuzzy_fireguard(tempVec(j), smokeFix(k), gasVec(i), P);
            if strcmp(fan, 'boost')
                MODE(i,j) = 2;
            elseif strcmp(fan, 'flow')
                MODE(i,j) = 1;
            end
        end
    end
    subplot(1, 3, k);
    imagesc(tempVec, gasVec, MODE);
    axis xy;
    caxis([0 2]);
    colormap([0.85 0.92 1; 0.25 0.55 1; 1 0.45 0.15]);
    xlabel('Suhu (degC)');
    ylabel('Gas MQ-6 (ppm)');
    title(sprintf('Asap = %d ppm', smokeFix(k)));
    cb = colorbar;
    cb.Ticks = [0 1 2];
    cb.TickLabels = {'OFF', 'FLOW', 'BOOST'};
end

%% 5) Permukaan bobot BOOST - FLOW -----------------------------------------
[T, G] = meshgrid(tempVec, gasVec);
DIFF = zeros(size(T));
for i = 1:numel(gasVec)
    for j = 1:numel(tempVec)
        [~, wF, wB] = fuzzy_fireguard(tempVec(j), 550, gasVec(i), P);
        DIFF(i,j) = wB - wF;
    end
end

figure('Name', 'Bobot BOOST - FLOW', 'Color', 'w');
surf(T, G, DIFF, 'EdgeColor', 'none');
shading interp;
view(45, 35);
caxis([-1 1]);
colormap(jet);
colorbar;
xlabel('Suhu (degC)');
ylabel('Gas MQ-6 (ppm)');
zlabel('wBoost - wFlow');
title('Asap 550 ppm: nilai > 0 berarti kipas BOOST');

%% 6) Perhitungan lengkap satu kasus ---------------------------------------
fprintf('\n=== 6. Perhitungan lengkap: suhu 58 C, asap 350 ppm, gas 700 ppm ===\n');
print_fuzzy_detail(58, 350, 700, P);

%% 7) (Opsional) simpan gambar ---------------------------------------------
% if ~exist('fig', 'dir'), mkdir('fig'); end
% print(figure(2), '-dpng', '-r150', fullfile('fig','peta_keputusan.png'));
% print(figure(3), '-dpng', '-r150', fullfile('fig','permukaan_bobot.png'));

fprintf('\nSelesai. Tutup jendela grafik bila tidak diperlukan.\n');
