Open CALPHAD node against the hidden truth's thermodynamics: 1000 designs drawn uniformly from each space, per truth seed. RMSE and bias in the feature's units; SD is the truth's own spread over the same designs.

| Campaign | Feature | Node | Seed | RMSE | Bias | R² | Spearman | Truth SD |
|---|---|---|---|---|---|---|---|---|
| flaime_al | Kou crack index (K) | open databases | 0 | 75.45 | -12 | 0.879 | 0.929 | 217.3 |
| flaime_al | Kou crack index (K) | open databases | 1 | 70.5 | -11.5 | 0.901 | 0.934 | 224.4 |
| flaime_al | liquidus (°C) | open databases | 0 | 114.4 | -84.1 | -1.096 | 0.206 | 78.99 |
| flaime_al | liquidus (°C) | open databases | 1 | 114.6 | -85.8 | -1.215 | 0.197 | 77 |
| flaime_al | freezing range (K) | open databases | 0 | 29.33 | +0.782 | 0.830 | 0.926 | 71.09 |
| flaime_al | freezing range (K) | open databases | 1 | 29.07 | +1.23 | 0.845 | 0.925 | 73.78 |
| onr_cu | beta at 900 °C (fraction) | old (the truth's own beta and kappa) | 0 | 3.777e-06 | -3.46e-08 | 1.000 | 1.000 | 0.04566 |
| onr_cu | beta at 900 °C (fraction) | old (the truth's own beta and kappa) | 1 | 4.911e-06 | +1.57e-07 | 1.000 | 1.000 | 0.05445 |
| onr_cu | beta at 900 °C (fraction) | calphad7 | 0 | 0.01251 | +0.00212 | 0.925 | 0.969 | 0.04566 |
| onr_cu | beta at 900 °C (fraction) | calphad7 | 1 | 0.01722 | +0.00311 | 0.900 | 0.948 | 0.05445 |
| onr_cu | kappa at 700 °C (fraction) | old (the truth's own beta and kappa) | 0 | 1.561e-06 | -9.23e-08 | 1.000 | 1.000 | 0.02914 |
| onr_cu | kappa at 700 °C (fraction) | old (the truth's own beta and kappa) | 1 | 1.166e-06 | +2.69e-08 | 1.000 | 1.000 | 0.02934 |
| onr_cu | kappa at 700 °C (fraction) | calphad7 | 0 | 0.01432 | +0.00164 | 0.759 | 0.984 | 0.02914 |
| onr_cu | kappa at 700 °C (fraction) | calphad7 | 1 | 0.01116 | +0.000633 | 0.855 | 0.979 | 0.02934 |
| onr_cu | liquidus (°C) | old (the truth's own beta and kappa) | 0 | 10.11 | -3.64 | 0.987 | 0.994 | 89.1 |
| onr_cu | liquidus (°C) | old (the truth's own beta and kappa) | 1 | 10.61 | -3.51 | 0.986 | 0.995 | 90.41 |
| onr_cu | liquidus (°C) | calphad7 | 0 | 10.11 | -3.64 | 0.987 | 0.994 | 89.1 |
| onr_cu | liquidus (°C) | calphad7 | 1 | 10.61 | -3.51 | 0.986 | 0.995 | 90.41 |
| onr_cu | freezing range (K) | old (the truth's own beta and kappa) | 0 | 11.86 | -6.19 | 0.991 | 0.988 | 123.5 |
| onr_cu | freezing range (K) | old (the truth's own beta and kappa) | 1 | 12.01 | -6.08 | 0.991 | 0.990 | 124.6 |
| onr_cu | freezing range (K) | calphad7 | 0 | 11.86 | -6.19 | 0.991 | 0.988 | 123.5 |
| onr_cu | freezing range (K) | calphad7 | 1 | 12.01 | -6.08 | 0.991 | 0.990 | 124.6 |

Rows with and without the patch (random_uniform, 45 days): identical, field by field (wall times aside).
