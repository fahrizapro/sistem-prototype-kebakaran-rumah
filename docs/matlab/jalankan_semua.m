%% JALANKAN_SEMUA
%  Satu perintah untuk menjalankan seluruh simulasi fuzzy Mamdani.
%
%  Cara pakai:
%     cd docs/matlab
%     jalankan_semua
%
%  Urutan yang dijalankan:
%     1) demo_fuzzy_fireguard  -> grafik + tabel 27 rule
%     2) tabel_fuzzy_mamdani   -> tabel perhitungan + CSV/XLSX
%     3) print_fuzzy_detail    -> contoh perhitungan langkah demi langkah
%
%  Tidak memerlukan Fuzzy Logic Toolbox.

here = fileparts(mfilename('fullpath'));
addpath(here);
cd(here);

fprintf('============================================================\n');
fprintf(' SIMULASI FUZZY MAMDANI - SISTEM PROTOTYPE KEBAKARAN RUMAH\n');
fprintf(' Folder: %s\n', here);
fprintf('============================================================\n');

% 1) Grafik + demo tabel 27 rule
demo_fuzzy_fireguard;

% 2) Tabel lengkap + simpan CSV/XLSX
%    (sekaligus mencetak contoh perhitungan langkah demi langkah)
tabel_fuzzy_mamdani;

% 3) Pesan akhir (pwd tetap folder ini karena kedua script tidak pindah folder)
fprintf('\nSelesai. Tabel CSV/XLSX ada di:\n  %s\n', fullfile(pwd, 'output'));
