%% JALANKAN_SEMUA
%  Jalankan versi sederhana fuzzy Mamdani.
%
%  Cara pakai:
%     cd docs/matlab
%     jalankan_semua
%
%  Isi: fungsi keanggotaan (1 figure), 27 rule, agregasi,
%  defuzzifikasi, dan hasil.

here = fileparts(mfilename('fullpath'));
addpath(here);
cd(here);

fprintf('============================================================\n');
fprintf(' SIMULASI FUZZY MAMDANI - VERSI SEDERHANA\n');
fprintf(' Folder: %s\n', here);
fprintf('============================================================\n');

fuzzy_sederhana;

fprintf('\nSelesai. Ubah nilai input di bagian "2) INPUT" pada fuzzy_sederhana.m\n');
