# NON INERT ZEROS. Cells reporting a 0.000 flip rate that are NOT inert.

Criterion O4 and O1 of the pre registration. A cell qualifies if its pooled flip count is 0
and either mean |dpref| exceeds 0.5 nats, or min |patched_pref| is within one grid step
(0.125) of the boundary, or it contains an exact tie.
**77 cells qualify.**

| run | layer | alpha | cond | legend | n | mean abs dpref [BCa] | min abs patched | n<=0.125 | ties | why |
|---|---|---|---|---|---|---|---|---|---|---|
| icb | 10 | 2.0 | sham | identity | 48 | 0.510 [0.406, 0.615] | 0.000 | 16 | 10 | effect 0.510 nats; one grid step from boundary; 10 exact tie(s) |
| icb | 12 | 2.0 | random | identity | 48 | 0.266 [0.203, 0.344] | 0.125 | 2 | 0 | one grid step from boundary |
| icb | 14 | 2.0 | index | identity | 48 | 0.448 [0.359, 0.547] | 0.000 | 6 | 2 | one grid step from boundary; 2 exact tie(s) |
| icb | 14 | 2.0 | sham | identity | 48 | 0.448 [0.380, 0.526] | 0.000 | 8 | 2 | one grid step from boundary; 2 exact tie(s) |
| icb-newitems | 12 | 2.0 | random | identity | 48 | 0.266 [0.198, 0.339] | 0.125 | 4 | 0 | one grid step from boundary |
| icb-newitems | 14 | 2.0 | index | identity | 48 | 0.458 [0.365, 0.557] | 0.000 | 6 | 2 | one grid step from boundary; 2 exact tie(s) |
| icb-newitems | 14 | 2.0 | sham | identity | 48 | 0.458 [0.391, 0.531] | 0.000 | 8 | 2 | one grid step from boundary; 2 exact tie(s) |
| icb-newitems | 8 | 2.0 | sham | identity | 48 | 0.260 [0.198, 0.328] | 0.125 | 4 | 0 | one grid step from boundary |
| icb-s17 | 12 | 2.0 | random | identity | 48 | 0.245 [0.182, 0.328] | 0.125 | 2 | 0 | one grid step from boundary |
| icb-s17 | 14 | 2.0 | index | identity | 48 | 0.453 [0.365, 0.557] | 0.000 | 8 | 4 | one grid step from boundary; 4 exact tie(s) |
| icb-s17 | 14 | 2.0 | sham | identity | 48 | 0.469 [0.396, 0.547] | 0.000 | 10 | 2 | one grid step from boundary; 2 exact tie(s) |
| icb-40 | 10 | 2.0 | sham | identity | 48 | 0.510 [0.406, 0.620] | 0.000 | 16 | 10 | effect 0.510 nats; one grid step from boundary; 10 exact tie(s) |
| icb-40 | 12 | 2.0 | random | identity | 48 | 0.266 [0.203, 0.349] | 0.125 | 2 | 0 | one grid step from boundary |
| icb-40 | 14 | 2.0 | index | identity | 48 | 0.448 [0.359, 0.547] | 0.000 | 6 | 2 | one grid step from boundary; 2 exact tie(s) |
| icb-40 | 14 | 2.0 | sham | identity | 48 | 0.448 [0.380, 0.526] | 0.000 | 8 | 2 | one grid step from boundary; 2 exact tie(s) |
| icb-40 | 8 | 2.0 | sham | identity | 48 | 0.276 [0.208, 0.349] | 0.125 | 4 | 0 | one grid step from boundary |
| main | 10 | 2.0 | sham | identity | 144 | 0.841 [0.757, 0.936] | 2.250 | 0 | 0 | effect 0.841 nats |
| main | 12 | 2.0 | sham | identity | 144 | 1.855 [1.756, 1.963] | 0.750 | 0 | 0 | effect 1.855 nats |
| main | 14 | 1.0 | sham | identity | 144 | 0.725 [0.688, 0.763] | 2.875 | 0 | 0 | effect 0.725 nats |
| main | 16 | 2.0 | sham | identity | 144 | 0.832 [0.799, 0.871] | 3.000 | 0 | 0 | effect 0.832 nats |
| main | 20 | 2.0 | sham | identity | 144 | 0.506 [0.490, 0.522] | 2.875 | 0 | 0 | effect 0.506 nats |
| s17-s1 | 10 | 2.0 | sham | identity | 144 | 0.841 [0.765, 0.935] | 2.125 | 0 | 0 | effect 0.841 nats |
| s17-s1 | 12 | 2.0 | sham | identity | 144 | 1.862 [1.766, 1.973] | 0.750 | 0 | 0 | effect 1.862 nats |
| s18-s1 | 10 | 2.0 | sham | identity | 144 | 0.852 [0.768, 0.943] | 2.250 | 0 | 0 | effect 0.852 nats |
| s18-s1 | 12 | 2.0 | sham | identity | 144 | 1.874 [1.777, 1.980] | 0.750 | 0 | 0 | effect 1.874 nats |
| s18-s1 | 14 | 2.0 | random | identity | 144 | 0.531 [0.469, 0.604] | 2.500 | 0 | 0 | effect 0.531 nats |
| main-stage2 | 10 | 1.0 | filler_mid | identity | 720 | 0.718 [0.653, 0.793] | 1.500 | 0 | 0 | effect 0.718 nats |
| main-stage2 | 6 | 2.0 | filler_mid | identity | 720 | 0.602 [0.547, 0.673] | 2.375 | 0 | 0 | effect 0.602 nats |
| main-stage2 | 6 | 2.0 | filler_pre | identity | 288 | 0.829 [0.731, 0.972] | 0.125 | 3 | 0 | effect 0.829 nats; one grid step from boundary |
| r1-random-sham | 12 | 2.0 | sham | identity | 144 | 0.613 [0.581, 0.649] | 3.125 | 0 | 0 | effect 0.613 nats |
| r1-sanity | 14 | 2.0 | sham | identity | 12 | 0.521 [0.406, 0.625] | 5.250 | 0 | 0 | effect 0.521 nats |
| dose-sweep | 10 | 2.5 | sham | identity | 144 | 1.746 [1.600, 1.916] | 0.125 | 1 | 0 | effect 1.746 nats; one grid step from boundary |
| dose-sweep | 10 | 3.0 | random | identity | 144 | 0.538 [0.461, 0.623] | 2.000 | 0 | 0 | effect 0.538 nats |
| dose-sweep | 12 | 1.5 | sham | identity | 144 | 0.856 [0.787, 0.930] | 2.250 | 0 | 0 | effect 0.856 nats |
| dose-sweep | 12 | 2.5 | random | identity | 144 | 0.553 [0.461, 0.667] | 1.750 | 0 | 0 | effect 0.553 nats |
| dose-sweep | 12 | 3.0 | random | identity | 144 | 0.912 [0.787, 1.053] | 2.000 | 0 | 0 | effect 0.912 nats |
| dose-sweep | 14 | 2.5 | random | identity | 144 | 0.818 [0.716, 0.937] | 2.375 | 0 | 0 | effect 0.818 nats |
| dose-sweep | 14 | 3.0 | random | identity | 144 | 1.240 [1.112, 1.398] | 1.750 | 0 | 0 | effect 1.240 nats |
| r2-sanity | 14 | 3.0 | random | identity | 12 | 2.000 [1.469, 2.563] | 2.375 | 0 | 0 | effect 2.000 nats |
| l12-prereg | 10 | 2.0 | sham | identity | 144 | 0.831 [0.766, 0.907] | 1.000 | 0 | 0 | effect 0.831 nats |
| l12-prereg | 10 | 3.0 | random | identity | 144 | 0.583 [0.488, 0.719] | 1.125 | 0 | 0 | effect 0.583 nats |
| l12-prereg | 12 | 2.5 | random | identity | 144 | 0.535 [0.443, 0.652] | 1.125 | 0 | 0 | effect 0.535 nats |
| l12-prereg | 12 | 3.0 | random | identity | 144 | 0.660 [0.568, 0.755] | 2.250 | 0 | 0 | effect 0.660 nats |
| l12-prereg | 14 | 2.0 | random | identity | 144 | 0.532 [0.461, 0.609] | 3.000 | 0 | 0 | effect 0.532 nats |
| l12-prereg | 14 | 2.5 | random | identity | 144 | 0.748 [0.655, 0.844] | 3.000 | 0 | 0 | effect 0.748 nats |
| l12-prereg | 14 | 3.0 | random | identity | 144 | 1.234 [1.133, 1.350] | 2.000 | 0 | 0 | effect 1.234 nats |
| r3-random-sham | 10 | 3.0 | sham | identity | 144 | 0.552 [0.503, 0.593] | 3.250 | 0 | 0 | effect 0.552 nats |
| r3-random-sham | 12 | 2.0 | sham | identity | 144 | 0.601 [0.567, 0.634] | 3.375 | 0 | 0 | effect 0.601 nats |
| r3-random-sham | 12 | 2.5 | sham | identity | 144 | 0.997 [0.964, 1.036] | 3.000 | 0 | 0 | effect 0.997 nats |
| r3-random-sham | 12 | 3.0 | sham | identity | 144 | 1.571 [1.523, 1.628] | 2.000 | 0 | 0 | effect 1.571 nats |
| r3-random-sham | 14 | 2.5 | sham | identity | 144 | 0.786 [0.750, 0.820] | 3.500 | 0 | 0 | effect 0.786 nats |
| r3-random-sham | 14 | 3.0 | sham | identity | 144 | 1.163 [1.124, 1.200] | 2.875 | 0 | 0 | effect 1.163 nats |
| r3-sanity | 12 | 3.0 | random | identity | 12 | 0.531 [0.312, 0.750] | 5.250 | 0 | 0 | effect 0.531 nats |
| r3-sanity | 12 | 3.0 | sham | identity | 12 | 3.552 [3.031, 3.833] | 1.125 | 0 | 0 | effect 3.552 nats |
| legend-identity | 10 | 2.0 | sham | identity | 144 | 0.808 [0.745, 0.880] | 1.250 | 0 | 0 | effect 0.808 nats |
| legend-identity | 12 | 2.0 | sham | identity | 144 | 1.817 [1.718, 1.921] | 0.000 | 1 | 1 | effect 1.817 nats; one grid step from boundary; 1 exact tie(s) |
| legend-identity | 12 | 2.5 | random | identity | 144 | 0.524 [0.437, 0.635] | 1.125 | 0 | 0 | effect 0.524 nats |
| legend-identity | 14 | 2.0 | random | identity | 144 | 0.523 [0.451, 0.600] | 3.000 | 0 | 0 | effect 0.523 nats |
| legend-identity | 14 | 2.5 | random | identity | 144 | 0.734 [0.643, 0.833] | 3.000 | 0 | 0 | effect 0.734 nats |
| legend-swapped | 10 | 2.0 | random | swapped | 144 | 0.503 [0.421, 0.645] | 1.875 | 0 | 0 | effect 0.503 nats |
| legend-swapped | 10 | 2.0 | sham | swapped | 144 | 0.893 [0.832, 0.957] | 1.750 | 0 | 0 | effect 0.893 nats |
| legend-swapped | 10 | 2.5 | random | swapped | 144 | 0.612 [0.513, 0.746] | 1.250 | 0 | 0 | effect 0.612 nats |
| legend-swapped | 10 | 2.5 | sham | swapped | 144 | 1.698 [1.601, 1.788] | 1.000 | 0 | 0 | effect 1.698 nats |
| legend-swapped | 12 | 2.0 | sham | swapped | 144 | 1.991 [1.876, 2.088] | 0.375 | 0 | 0 | effect 1.991 nats |
| legend-swapped | 12 | 2.5 | random | swapped | 144 | 0.689 [0.564, 0.856] | 1.625 | 0 | 0 | effect 0.689 nats |
| legend-swapped | 12 | 2.5 | sham | swapped | 144 | 2.718 [2.612, 2.824] | 0.250 | 0 | 0 | effect 2.718 nats |
| legend-swapped | 14 | 2.0 | random | swapped | 144 | 0.591 [0.497, 0.704] | 1.000 | 0 | 0 | effect 0.591 nats |
| legend-swapped | 14 | 2.0 | sham | swapped | 144 | 3.010 [2.890, 3.117] | 0.250 | 0 | 0 | effect 3.010 nats |
| legend-swapped | 14 | 2.5 | random | swapped | 144 | 0.753 [0.648, 0.873] | 1.875 | 0 | 0 | effect 0.753 nats |
| legend-swapped | 14 | 2.5 | sham | swapped | 144 | 4.013 [3.859, 4.162] | 0.000 | 2 | 1 | effect 4.013 nats; one grid step from boundary; 1 exact tie(s) |
| legend-sanity | 12 | 2.0 | random | swapped | 8 | 0.531 [n/a] | 4.250 | 0 | 0 | effect 0.531 nats |
| legend-sanity | 12 | 2.0 | sham | swapped | 8 | 1.500 [n/a] | 3.500 | 0 | 0 | effect 1.500 nats |
| fresh-refit | 10 | 2.0 | sham | identity | 144 | 0.808 [0.747, 0.877] | 1.250 | 0 | 0 | effect 0.808 nats |
| fresh-refit | 12 | 2.0 | sham | identity | 144 | 1.817 [1.720, 1.915] | 0.000 | 1 | 1 | effect 1.817 nats; one grid step from boundary; 1 exact tie(s) |
| fresh-refit | 14 | 2.0 | random | identity | 144 | 0.523 [0.451, 0.602] | 3.000 | 0 | 0 | effect 0.523 nats |
| idefics3-dose | 10 | 1.5 | random | identity | 144 | 0.517 [0.456, 0.582] | 0.062 | 2 | 0 | effect 0.517 nats; one grid step from boundary |
| idefics3-main | 14 | 2.0 | random | identity | 144 | 0.131 [0.111, 0.155] | 0.062 | 1 | 0 | one grid step from boundary |

---

# SHAM VS RANDOM AT A SHARED ZERO. O1 test.

Cells where sham and random BOTH report pooled flips = 0. Non overlapping mean |dpref|
BCa intervals fire O1: the identical primary outcome hides a separable effect size.

| run | layer | alpha | legend | sham 0? | random 0? | sham mean abs dpref [BCa] | random mean abs dpref [BCa] | ratio | intervals overlap? |
|---|---|---|---|---|---|---|---|---|---|
| icb | 10 | 2.0 | identity | 0/48 | 0/48 | 0.510 [0.406, 0.615] | 0.203 [0.141, 0.292] | 2.51 | **NO, O1 FIRES** |
| icb | 14 | 2.0 | identity | 0/48 | 0/48 | 0.448 [0.380, 0.526] | 0.167 [0.115, 0.229] | 2.69 | **NO, O1 FIRES** |
| icb-newitems | 14 | 2.0 | identity | 0/48 | 0/48 | 0.458 [0.391, 0.531] | 0.135 [0.089, 0.193] | 3.38 | **NO, O1 FIRES** |
| icb-newitems | 8 | 2.0 | identity | 0/48 | 0/48 | 0.260 [0.198, 0.328] | 0.156 [0.109, 0.203] | 1.67 | YES |
| icb-s17 | 14 | 2.0 | identity | 0/48 | 0/48 | 0.469 [0.396, 0.547] | 0.167 [0.115, 0.229] | 2.81 | **NO, O1 FIRES** |
| icb-s17 | 8 | 2.0 | identity | 0/48 | 0/48 | 0.286 [0.214, 0.365] | 0.125 [0.089, 0.167] | 2.29 | **NO, O1 FIRES** |
| icb-40 | 10 | 2.0 | identity | 0/48 | 0/48 | 0.510 [0.406, 0.620] | 0.203 [0.141, 0.286] | 2.51 | **NO, O1 FIRES** |
| icb-40 | 14 | 2.0 | identity | 0/48 | 0/48 | 0.448 [0.380, 0.526] | 0.167 [0.115, 0.234] | 2.69 | **NO, O1 FIRES** |
| icb-40 | 8 | 2.0 | identity | 0/48 | 0/48 | 0.276 [0.208, 0.349] | 0.141 [0.094, 0.198] | 1.96 | **NO, O1 FIRES** |
| main | 0 | 0.5 | identity | 0/144 | 0/144 | 0.050 [0.042, 0.059] | 0.045 [0.036, 0.054] | 1.12 | YES |
| main | 0 | 1.0 | identity | 0/144 | 0/144 | 0.051 [0.041, 0.063] | 0.053 [0.043, 0.063] | 0.97 | YES |
| main | 0 | 2.0 | identity | 0/144 | 0/144 | 0.052 [0.043, 0.063] | 0.049 [0.040, 0.061] | 1.05 | YES |
| main | 10 | 0.5 | identity | 0/144 | 0/144 | 0.132 [0.121, 0.145] | 0.084 [0.068, 0.100] | 1.57 | **NO, O1 FIRES** |
| main | 10 | 1.0 | identity | 0/144 | 0/144 | 0.242 [0.223, 0.263] | 0.149 [0.123, 0.181] | 1.62 | **NO, O1 FIRES** |
| main | 10 | 2.0 | identity | 0/144 | 0/144 | 0.841 [0.757, 0.936] | 0.331 [0.278, 0.393] | 2.54 | **NO, O1 FIRES** |
| main | 12 | 0.5 | identity | 0/144 | 0/144 | 0.134 [0.120, 0.150] | 0.089 [0.074, 0.106] | 1.50 | **NO, O1 FIRES** |
| main | 12 | 1.0 | identity | 0/144 | 0/144 | 0.306 [0.268, 0.339] | 0.176 [0.156, 0.201] | 1.73 | **NO, O1 FIRES** |
| main | 12 | 2.0 | identity | 0/144 | 0/144 | 1.855 [1.756, 1.963] | 0.344 [0.290, 0.416] | 5.40 | **NO, O1 FIRES** |
| main | 14 | 0.5 | identity | 0/144 | 0/144 | 0.142 [0.124, 0.164] | 0.100 [0.082, 0.122] | 1.43 | **NO, O1 FIRES** |
| main | 14 | 1.0 | identity | 0/144 | 0/144 | 0.725 [0.688, 0.763] | 0.173 [0.144, 0.208] | 4.20 | **NO, O1 FIRES** |
| main | 16 | 0.5 | identity | 0/144 | 0/144 | 0.076 [0.061, 0.092] | 0.059 [0.049, 0.070] | 1.28 | YES |
| main | 16 | 1.0 | identity | 0/144 | 0/144 | 0.217 [0.198, 0.243] | 0.095 [0.081, 0.112] | 2.27 | **NO, O1 FIRES** |
| main | 16 | 2.0 | identity | 0/144 | 0/144 | 0.832 [0.799, 0.871] | 0.233 [0.203, 0.262] | 3.58 | **NO, O1 FIRES** |
| main | 18 | 0.5 | identity | 0/144 | 0/144 | 0.063 [0.053, 0.075] | 0.049 [0.040, 0.062] | 1.28 | YES |
| main | 18 | 1.0 | identity | 0/144 | 0/144 | 0.085 [0.073, 0.098] | 0.069 [0.056, 0.082] | 1.24 | YES |
| main | 18 | 2.0 | identity | 0/144 | 0/144 | 0.441 [0.420, 0.464] | 0.121 [0.103, 0.138] | 3.65 | **NO, O1 FIRES** |
| main | 2 | 0.5 | identity | 0/144 | 0/144 | 0.052 [0.041, 0.064] | 0.054 [0.044, 0.064] | 0.97 | YES |
| main | 2 | 1.0 | identity | 0/144 | 0/144 | 0.049 [0.040, 0.060] | 0.059 [0.049, 0.068] | 0.84 | YES |
| main | 2 | 2.0 | identity | 0/144 | 0/144 | 0.066 [0.056, 0.076] | 0.063 [0.053, 0.074] | 1.04 | YES |
| main | 20 | 0.5 | identity | 0/144 | 0/144 | 0.084 [0.074, 0.094] | 0.035 [0.026, 0.045] | 2.42 | **NO, O1 FIRES** |
| main | 20 | 1.0 | identity | 0/144 | 0/144 | 0.170 [0.160, 0.182] | 0.043 [0.033, 0.052] | 4.00 | **NO, O1 FIRES** |
| main | 20 | 2.0 | identity | 0/144 | 0/144 | 0.506 [0.490, 0.522] | 0.049 [0.039, 0.061] | 10.23 | **NO, O1 FIRES** |
| main | 22 | 0.5 | identity | 0/144 | 0/144 | 0.057 [0.048, 0.068] | 0.045 [0.036, 0.056] | 1.27 | YES |
| main | 22 | 1.0 | identity | 0/144 | 0/144 | 0.104 [0.091, 0.116] | 0.046 [0.037, 0.056] | 2.26 | **NO, O1 FIRES** |
| main | 22 | 2.0 | identity | 0/144 | 0/144 | 0.233 [0.220, 0.244] | 0.039 [0.027, 0.055] | 5.96 | **NO, O1 FIRES** |
| main | 24 | 0.5 | identity | 0/144 | 0/144 | 0.044 [0.036, 0.055] | 0.035 [0.026, 0.043] | 1.27 | YES |
| main | 24 | 1.0 | identity | 0/144 | 0/144 | 0.053 [0.043, 0.062] | 0.038 [0.031, 0.045] | 1.39 | YES |
| main | 24 | 2.0 | identity | 0/144 | 0/144 | 0.069 [0.057, 0.082] | 0.046 [0.037, 0.054] | 1.51 | **NO, O1 FIRES** |
| main | 26 | 0.5 | identity | 0/144 | 0/144 | 0.030 [0.023, 0.037] | 0.023 [0.016, 0.033] | 1.26 | YES |
| main | 26 | 1.0 | identity | 0/144 | 0/144 | 0.029 [0.021, 0.036] | 0.017 [0.011, 0.024] | 1.65 | YES |
| main | 26 | 2.0 | identity | 0/144 | 0/144 | 0.047 [0.037, 0.057] | 0.034 [0.026, 0.043] | 1.38 | YES |
| main | 4 | 0.5 | identity | 0/144 | 0/144 | 0.063 [0.052, 0.071] | 0.051 [0.042, 0.062] | 1.22 | YES |
| main | 4 | 1.0 | identity | 0/144 | 0/144 | 0.068 [0.055, 0.082] | 0.060 [0.048, 0.076] | 1.13 | YES |
| main | 4 | 2.0 | identity | 0/144 | 0/144 | 0.095 [0.079, 0.113] | 0.090 [0.076, 0.104] | 1.05 | YES |
| main | 6 | 0.5 | identity | 0/144 | 0/144 | 0.088 [0.076, 0.100] | 0.055 [0.044, 0.068] | 1.60 | **NO, O1 FIRES** |
| main | 6 | 1.0 | identity | 0/144 | 0/144 | 0.146 [0.130, 0.161] | 0.082 [0.066, 0.100] | 1.79 | **NO, O1 FIRES** |
| main | 6 | 2.0 | identity | 0/144 | 0/144 | 0.269 [0.240, 0.306] | 0.176 [0.156, 0.199] | 1.53 | **NO, O1 FIRES** |
| main | 8 | 0.5 | identity | 0/144 | 0/144 | 0.101 [0.087, 0.115] | 0.069 [0.058, 0.081] | 1.47 | **NO, O1 FIRES** |
| main | 8 | 1.0 | identity | 0/144 | 0/144 | 0.183 [0.164, 0.209] | 0.094 [0.077, 0.111] | 1.95 | **NO, O1 FIRES** |
| main | 8 | 2.0 | identity | 0/144 | 0/144 | 0.341 [0.307, 0.379] | 0.194 [0.155, 0.247] | 1.75 | **NO, O1 FIRES** |
| s17-s1 | 10 | 2.0 | identity | 0/144 | 0/144 | 0.841 [0.765, 0.935] | 0.287 [0.247, 0.345] | 2.93 | **NO, O1 FIRES** |
| s17-s1 | 12 | 2.0 | identity | 0/144 | 0/144 | 1.862 [1.766, 1.973] | 0.309 [0.260, 0.378] | 6.03 | **NO, O1 FIRES** |
| s17-s1 | 8 | 2.0 | identity | 0/144 | 0/144 | 0.339 [0.305, 0.375] | 0.230 [0.201, 0.265] | 1.48 | **NO, O1 FIRES** |
| s18-s1 | 10 | 2.0 | identity | 0/144 | 0/144 | 0.852 [0.768, 0.943] | 0.277 [0.238, 0.359] | 3.08 | **NO, O1 FIRES** |
| s18-s1 | 12 | 2.0 | identity | 0/144 | 0/144 | 1.874 [1.777, 1.980] | 0.316 [0.278, 0.365] | 5.93 | **NO, O1 FIRES** |
| s18-s1 | 8 | 2.0 | identity | 0/144 | 0/144 | 0.344 [0.309, 0.380] | 0.184 [0.161, 0.214] | 1.87 | **NO, O1 FIRES** |
| dose-sweep | 10 | 1.5 | identity | 0/144 | 0/144 | 0.418 [0.384, 0.464] | 0.197 [0.171, 0.228] | 2.12 | **NO, O1 FIRES** |
| dose-sweep | 10 | 2.5 | identity | 0/144 | 0/144 | 1.746 [1.600, 1.916] | 0.399 [0.332, 0.476] | 4.37 | **NO, O1 FIRES** |
| dose-sweep | 12 | 1.5 | identity | 0/144 | 0/144 | 0.856 [0.787, 0.930] | 0.220 [0.189, 0.253] | 3.88 | **NO, O1 FIRES** |
| l12-prereg | 10 | 2.0 | identity | 0/144 | 0/144 | 0.831 [0.766, 0.907] | 0.293 [0.244, 0.348] | 2.84 | **NO, O1 FIRES** |
| r3-sanity | 12 | 3.0 | identity | 0/12 | 0/12 | 3.552 [3.031, 3.833] | 0.531 [0.312, 0.750] | 6.69 | **NO, O1 FIRES** |
| legend-identity | 10 | 2.0 | identity | 0/144 | 0/144 | 0.808 [0.745, 0.880] | 0.291 [0.244, 0.348] | 2.78 | **NO, O1 FIRES** |
| legend-identity | 12 | 2.0 | identity | 0/144 | 0/144 | 1.817 [1.718, 1.921] | 0.374 [0.331, 0.430] | 4.86 | **NO, O1 FIRES** |
| legend-swapped | 10 | 2.0 | swapped | 0/144 | 0/144 | 0.893 [0.832, 0.957] | 0.503 [0.421, 0.645] | 1.78 | **NO, O1 FIRES** |
| legend-swapped | 10 | 2.5 | swapped | 0/144 | 0/144 | 1.698 [1.601, 1.788] | 0.612 [0.513, 0.746] | 2.77 | **NO, O1 FIRES** |
| legend-swapped | 12 | 2.0 | swapped | 0/144 | 0/144 | 1.991 [1.876, 2.088] | 0.470 [0.399, 0.574] | 4.24 | **NO, O1 FIRES** |
| legend-swapped | 12 | 2.5 | swapped | 0/144 | 0/144 | 2.718 [2.612, 2.824] | 0.689 [0.564, 0.856] | 3.94 | **NO, O1 FIRES** |
| legend-swapped | 14 | 2.0 | swapped | 0/144 | 0/144 | 3.010 [2.890, 3.117] | 0.591 [0.497, 0.704] | 5.09 | **NO, O1 FIRES** |
| legend-swapped | 14 | 2.5 | swapped | 0/144 | 0/144 | 4.013 [3.859, 4.162] | 0.753 [0.648, 0.873] | 5.33 | **NO, O1 FIRES** |
| legend-sanity | 12 | 2.0 | swapped | 0/8 | 0/8 | 1.500 [n/a] | 0.531 [n/a] | 2.82 | n/a |
| fresh-refit | 10 | 2.0 | identity | 0/144 | 0/144 | 0.808 [0.747, 0.877] | 0.291 [0.246, 0.348] | 2.78 | **NO, O1 FIRES** |
| fresh-refit | 12 | 2.0 | identity | 0/144 | 0/144 | 1.817 [1.720, 1.915] | 0.374 [0.331, 0.428] | 4.86 | **NO, O1 FIRES** |
| idefics3-main | 16 | 2.0 | identity | 0/144 | 0/144 | 0.145 [0.121, 0.174] | 0.105 [0.091, 0.126] | 1.37 | YES |

**O1 fires in 52 cells.**