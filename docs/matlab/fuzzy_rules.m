function [R, labels] = fuzzy_rules()
%FUZZY_RULES  Rule base 3x3x3 (suhu x asap x gas).
%
%   [R, labels] = fuzzy_rules()
%
%   R(t,s,g) = konsekuen rule:
%     'F' = FLOW
%     'B' = BOOST
%     'S' = BOOST + sprinkler
%
%   labels.temp/smoke/gas = nama himpunan (1x3 cell)
%   labels.cons           = nama konsekuen (1x3 cell, urut F/B/S)
%
%   Rule base ini identik dengan:
%     firmware: RULES[suhu][gas][asap]
%     web     : RULES[gas][suhu][asap]

R = repmat('F', 3, 3, 3);
R(:,:,1) = ['FFB'; 'FFB'; 'BBS'];   % gas RENDAH
R(:,:,2) = ['FBB'; 'BBB'; 'SSS'];   % gas SEDANG
R(:,:,3) = ['BBB'; 'BBB'; 'SSS'];   % gas TINGGI

labels.temp  = {'AMAN', 'WASPADA', 'BAHAYA'};
labels.smoke = {'RENDAH', 'SEDANG', 'TINGGI'};
labels.gas   = {'RENDAH', 'SEDANG', 'TINGGI'};
labels.cons  = {'FLOW', 'BOOST', 'BOOST + sprinkler'};  % urut F, B, S
end
