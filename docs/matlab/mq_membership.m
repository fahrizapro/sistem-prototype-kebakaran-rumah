function mu = mq_membership(x, L, H)
%MQ_MEMBERSHIP  Derajat keanggotaan 3 himpunan dari 2 batas.
%
%   mu = mq_membership(x, L, H) mengembalikan [rendah sedang tinggi].
%
%   Bentuknya sama persis dengan membership() di src/lib/db.ts dan firmware:
%     rendah : 1 sampai L, turun linear ke 0 di L + d
%     sedang : segitiga L -> (L+H)/2 -> H
%     tinggi : 0 sampai H - d, naik linear ke 1 di H
%   dengan d = (H - L) / 4.
%
%   Contoh: mq_membership(45, 35, 55) -> [0 1 0]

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
