%% TABEL_FUZZY_MAMDANI
%  Menghasilkan tabel lengkap perhitungan fuzzy Mamdani:
%    1) 27 rule pada titik puncak himpunan
%    2) ringkasan perhitungan (mu, wFlow, wBoost, centroid, keputusan)
%    3) rule aktif untuk setiap kasus
%
%  Jalankan di MATLAB:
%     cd docs/matlab
%     tabel_fuzzy_mamdani
%
%  Hasil:
%    - tampil di Command Window
%    - output/tabel_27_rule.csv
%    - output/tabel_perhitungan.csv
%    - output/tabel_rule_aktif.csv
%    - output/tabel_fuzzy_mamdani.xlsx (3 sheet, bila didukung)
%
%  Tidak memerlukan Fuzzy Logic Toolbox.

clear; clc;

P = fuzzy_params();
outDir = fullfile(fileparts(mfilename('fullpath')), 'output');
if ~exist(outDir, 'dir')
    mkdir(outDir);
end

%% 1) Tabel 27 rule pada puncak himpunan -------------------------------
tp = [30 45 60];          % puncak AMAN / WASPADA / BAHAYA
sp = [300 500 700];       % puncak RENDAH / SEDANG / TINGGI (asap)
gp = [300 1250 2500];     % puncak RENDAH / SEDANG / TINGGI (gas)
tn = {'AMAN', 'WASPADA', 'BAHAYA'};
sn = {'RENDAH', 'SEDANG', 'TINGGI'};
gn = {'RENDAH', 'SEDANG', 'TINGGI'};

rows = cell(27, 11);
k = 0;
for t = 1:3
    for g = 1:3
        for s = 1:3
            k = k + 1;
            d = fuzzy_mamdani_detail(tp(t), sp(s), gp(g), P);
            rows(k, :) = {tn{t}, gn{g}, sn{s}, tp(t), sp(s), gp(g), ...
                d.wFlow, d.wBoost, d.crisp, upper(d.fan), ...
                ternary(d.sprinkler, 'NYALA', 'mati')};
        end
    end
end

T1 = cell2table(rows, 'VariableNames', ...
    {'Suhu', 'Gas', 'Asap', 'Suhu_C', 'Asap_ppm', 'Gas_ppm', ...
     'wFlow', 'wBoost', 'Centroid', 'Kipas', 'Sprinkler'});

%% 2) Ringkasan perhitungan beberapa kasus -----------------------------
kasus = { ...
    'udara bersih',   30,   300,   400; ...
    'asap sedang',    32,   550,   600; ...
    'gas LPG tinggi', 33,   400,  2600; ...
    'suhu tinggi',    58,   350,   700; ...
    'kebakaran',      65,  1200,  4000 };

n = size(kasus, 1);
muT = zeros(n, 3);
muS = zeros(n, 3);
muG = zeros(n, 3);
wFlow = zeros(n, 1);
wBoost = zeros(n, 1);
centroid = zeros(n, 1);
kipas = cell(n, 1);
sprinkler = cell(n, 1);
details = cell(n, 1);

for i = 1:n
    d = fuzzy_mamdani_detail(kasus{i,2}, kasus{i,3}, kasus{i,4}, P);
    details{i} = d;
    muT(i, :) = d.mu.temp;
    muS(i, :) = d.mu.smoke;
    muG(i, :) = d.mu.gas;
    wFlow(i) = d.wFlow;
    wBoost(i) = d.wBoost;
    centroid(i) = d.crisp;
    kipas{i} = upper(d.fan);
    sprinkler{i} = ternary(d.sprinkler, 'NYALA', 'mati');
end

T2 = table(kasus(:,1), cell2mat(kasus(:,2)), cell2mat(kasus(:,3)), cell2mat(kasus(:,4)), ...
    muT(:,1), muT(:,2), muT(:,3), ...
    muS(:,1), muS(:,2), muS(:,3), ...
    muG(:,1), muG(:,2), muG(:,3), ...
    wFlow, wBoost, centroid, kipas, sprinkler, ...
    'VariableNames', ...
    {'Kondisi', 'Suhu_C', 'Asap_ppm', 'Gas_ppm', ...
     'Suhu_AMAN', 'Suhu_WASPADA', 'Suhu_BAHAYA', ...
     'Asap_RENDAH', 'Asap_SEDANG', 'Asap_TINGGI', ...
     'Gas_RENDAH', 'Gas_SEDANG', 'Gas_TINGGI', ...
     'wFlow', 'wBoost', 'Centroid', 'Kipas', 'Sprinkler'});

%% 3) Rule aktif per kasus ---------------------------------------------
rows = {};
for i = 1:n
    A = details{i}.active;
    for j = 1:height(A)
        rows(end+1, :) = {kasus{i,1}, A.No(j), A.Gas{j}, A.Suhu{j}, ...
            A.Asap{j}, A.alpha(j), A.Konsekuen{j}}; %#ok<SAGROW>
    end
end

T3 = cell2table(rows, 'VariableNames', ...
    {'Kasus', 'No', 'Gas', 'Suhu', 'Asap', 'alpha', 'Konsekuen'});

%% 4) Tampilkan ---------------------------------------------------------
fprintf('\n================ TABEL 1: 27 RULE (PUNCAK HIMPUNAN) ================\n');
disp(T1);

fprintf('\n================ TABEL 2: RINGKASAN PERHITUNGAN ===================\n');
disp(T2);

fprintf('\n================ TABEL 3: RULE AKTIF TIAP KASUS ====================\n');
disp(T3);

%% 5) Simpan ------------------------------------------------------------
writetable(T1, fullfile(outDir, 'tabel_27_rule.csv'));
writetable(T2, fullfile(outDir, 'tabel_perhitungan.csv'));
writetable(T3, fullfile(outDir, 'tabel_rule_aktif.csv'));

xlsxFile = fullfile(outDir, 'tabel_fuzzy_mamdani.xlsx');
try
    if exist(xlsxFile, 'file')
        delete(xlsxFile);
    end
    writetable(T1, xlsxFile, 'Sheet', '27 Rule');
    writetable(T2, xlsxFile, 'Sheet', 'Perhitungan');
    writetable(T3, xlsxFile, 'Sheet', 'Rule Aktif');
    fprintf('\nTersimpan: %s (3 sheet)\n', xlsxFile);
catch err
    fprintf('\nXLSX gagal (%s). CSV tetap tersimpan.\n', err.message);
end

fprintf('CSV tersimpan di: %s\n', outDir);

%% 6) Tabel alpha 27 rule untuk satu contoh -----------------------------
dContoh = fuzzy_mamdani_detail(58, 350, 700, P);
writetable(dContoh.rules, fullfile(outDir, 'tabel_alpha_contoh.csv'));
fprintf('\n=========== TABEL 4: ALPHA 27 RULE (58 C / 350 ppm / 700 ppm) ===========\n');
disp(dContoh.rules);

%% 7) Contoh perhitungan lengkap satu kasus -----------------------------
print_fuzzy_detail(58, 350, 700, P);

% ------------------------------------------------------------------------
function s = ternary(cond, a, b)
if cond
    s = a;
else
    s = b;
end
end
