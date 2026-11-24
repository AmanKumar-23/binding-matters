# Pilot P0: tables (analysis/pilot.py)

Configurations: busy-wait 0 ms, re-warm 0, busy-wait 0 ms, re-warm 50, busy-wait 1 ms, re-warm 0, busy-wait 1 ms, re-warm 50; 21600 E1 rows; 0 failed runs; thermal_end values ['0']

## Spread (median and IQR per cell)

| config | latency_ms | protocol | n | ok | median_ms | iqr_ms | iqr_pct | p95_ms | fetch_ms | cpu_ms |
|---|---|---|---|---|---|---|---|---|---|---|
| busy-wait 0 ms, re-warm 0 | 0.000 | baseline | 200 | 200 | 0.194 | 0.007 | 3.798 | 0.266 | 0.000 | 0.202 |
| busy-wait 0 ms, re-warm 0 | 0.000 | ch_off | 200 | 200 | 1.265 | 0.057 | 4.508 | 1.613 | 0.931 | 0.810 |
| busy-wait 0 ms, re-warm 0 | 0.000 | ch_on | 200 | 200 | 1.263 | 0.047 | 3.692 | 1.730 | 0.926 | 0.809 |
| busy-wait 0 ms, re-warm 0 | 0.000 | hovelmanns_off | 200 | 200 | 1.240 | 0.040 | 3.258 | 1.571 | 0.925 | 0.788 |
| busy-wait 0 ms, re-warm 0 | 0.000 | hovelmanns_on | 200 | 200 | 1.242 | 0.047 | 3.808 | 1.625 | 0.927 | 0.791 |
| busy-wait 0 ms, re-warm 0 | 0.000 | muckle_pp_off | 200 | 200 | 1.221 | 0.050 | 4.104 | 1.663 | 0.923 | 0.771 |
| busy-wait 0 ms, re-warm 0 | 0.000 | muckle_pp_on | 200 | 200 | 1.222 | 0.040 | 3.290 | 1.583 | 0.922 | 0.774 |
| busy-wait 0 ms, re-warm 0 | 0.000 | muckle_sharp_off | 200 | 200 | 1.362 | 0.047 | 3.472 | 1.762 | 0.914 | 0.915 |
| busy-wait 0 ms, re-warm 0 | 0.000 | muckle_sharp_on | 200 | 200 | 1.372 | 0.051 | 3.731 | 1.698 | 0.921 | 0.921 |
| busy-wait 0 ms, re-warm 0 | 10.000 | baseline | 200 | 200 | 0.945 | 0.445 | 47.116 | 1.397 | 0.000 | 0.991 |
| busy-wait 0 ms, re-warm 0 | 10.000 | ch_off | 200 | 200 | 27.462 | 0.966 | 3.518 | 29.207 | 25.842 | 3.886 |
| busy-wait 0 ms, re-warm 0 | 10.000 | ch_on | 200 | 200 | 27.489 | 0.788 | 2.866 | 29.347 | 25.823 | 3.963 |
| busy-wait 0 ms, re-warm 0 | 10.000 | hovelmanns_off | 200 | 200 | 27.449 | 0.791 | 2.881 | 28.711 | 25.837 | 3.879 |
| busy-wait 0 ms, re-warm 0 | 10.000 | hovelmanns_on | 200 | 200 | 27.378 | 0.923 | 3.370 | 28.623 | 25.831 | 3.826 |
| busy-wait 0 ms, re-warm 0 | 10.000 | muckle_pp_off | 200 | 200 | 27.661 | 1.190 | 4.302 | 29.201 | 26.011 | 4.025 |
| busy-wait 0 ms, re-warm 0 | 10.000 | muckle_pp_on | 200 | 200 | 27.618 | 1.128 | 4.086 | 29.416 | 25.943 | 4.115 |
| busy-wait 0 ms, re-warm 0 | 10.000 | muckle_sharp_off | 200 | 200 | 28.343 | 1.375 | 4.852 | 30.605 | 25.905 | 4.742 |
| busy-wait 0 ms, re-warm 0 | 10.000 | muckle_sharp_on | 200 | 200 | 28.374 | 1.341 | 4.725 | 30.681 | 25.947 | 4.757 |
| busy-wait 0 ms, re-warm 0 | 50.000 | baseline | 200 | 200 | 1.462 | 0.362 | 24.773 | 1.879 | 0.000 | 1.518 |
| busy-wait 0 ms, re-warm 0 | 50.000 | ch_off | 200 | 200 | 113.702 | 1.217 | 1.070 | 115.182 | 110.711 | 7.832 |
| busy-wait 0 ms, re-warm 0 | 50.000 | ch_on | 200 | 200 | 113.838 | 1.299 | 1.141 | 115.418 | 110.825 | 7.846 |
| busy-wait 0 ms, re-warm 0 | 50.000 | hovelmanns_off | 200 | 200 | 113.654 | 1.241 | 1.092 | 115.221 | 110.685 | 7.856 |
| busy-wait 0 ms, re-warm 0 | 50.000 | hovelmanns_on | 200 | 200 | 113.796 | 1.142 | 1.003 | 115.118 | 110.755 | 7.923 |
| busy-wait 0 ms, re-warm 0 | 50.000 | muckle_pp_off | 200 | 200 | 113.823 | 0.861 | 0.757 | 115.205 | 110.743 | 7.923 |
| busy-wait 0 ms, re-warm 0 | 50.000 | muckle_pp_on | 200 | 200 | 113.752 | 1.150 | 1.011 | 115.136 | 110.672 | 7.949 |
| busy-wait 0 ms, re-warm 0 | 50.000 | muckle_sharp_off | 200 | 200 | 114.897 | 1.172 | 1.020 | 116.391 | 110.766 | 8.958 |
| busy-wait 0 ms, re-warm 0 | 50.000 | muckle_sharp_on | 200 | 200 | 114.914 | 1.181 | 1.028 | 116.388 | 110.755 | 9.028 |
| busy-wait 0 ms, re-warm 50 | 0.000 | baseline | 200 | 200 | 0.193 | 0.005 | 2.521 | 0.205 | 0.000 | 0.201 |
| busy-wait 0 ms, re-warm 50 | 0.000 | ch_off | 200 | 200 | 1.251 | 0.040 | 3.165 | 1.294 | 0.919 | 0.802 |
| busy-wait 0 ms, re-warm 50 | 0.000 | ch_on | 200 | 200 | 1.258 | 0.035 | 2.794 | 1.302 | 0.923 | 0.807 |
| busy-wait 0 ms, re-warm 50 | 0.000 | hovelmanns_off | 200 | 200 | 1.234 | 0.037 | 2.966 | 1.266 | 0.920 | 0.784 |
| busy-wait 0 ms, re-warm 50 | 0.000 | hovelmanns_on | 200 | 200 | 1.236 | 0.032 | 2.570 | 1.289 | 0.922 | 0.786 |
| busy-wait 0 ms, re-warm 50 | 0.000 | muckle_pp_off | 200 | 200 | 1.211 | 0.031 | 2.525 | 1.253 | 0.916 | 0.764 |
| busy-wait 0 ms, re-warm 50 | 0.000 | muckle_pp_on | 200 | 200 | 1.218 | 0.034 | 2.773 | 1.261 | 0.918 | 0.770 |
| busy-wait 0 ms, re-warm 50 | 0.000 | muckle_sharp_off | 200 | 200 | 1.362 | 0.025 | 1.821 | 1.398 | 0.914 | 0.914 |
| busy-wait 0 ms, re-warm 50 | 0.000 | muckle_sharp_on | 200 | 200 | 1.362 | 0.035 | 2.605 | 1.403 | 0.915 | 0.915 |
| busy-wait 0 ms, re-warm 50 | 10.000 | baseline | 200 | 200 | 0.898 | 0.356 | 39.620 | 1.412 | 0.000 | 0.923 |
| busy-wait 0 ms, re-warm 50 | 10.000 | ch_off | 200 | 200 | 30.171 | 2.925 | 9.695 | 33.059 | 28.438 | 4.826 |
| busy-wait 0 ms, re-warm 50 | 10.000 | ch_on | 200 | 200 | 30.235 | 3.610 | 11.938 | 32.999 | 28.425 | 4.831 |
| busy-wait 0 ms, re-warm 50 | 10.000 | hovelmanns_off | 200 | 200 | 30.212 | 2.792 | 9.241 | 33.115 | 28.410 | 4.795 |
| busy-wait 0 ms, re-warm 50 | 10.000 | hovelmanns_on | 200 | 200 | 30.268 | 3.044 | 10.058 | 32.900 | 28.447 | 4.836 |
| busy-wait 0 ms, re-warm 50 | 10.000 | muckle_pp_off | 200 | 200 | 30.488 | 3.524 | 11.558 | 33.441 | 28.660 | 4.915 |
| busy-wait 0 ms, re-warm 50 | 10.000 | muckle_pp_on | 200 | 200 | 30.531 | 3.011 | 9.862 | 33.208 | 28.685 | 4.965 |
| busy-wait 0 ms, re-warm 50 | 10.000 | muckle_sharp_off | 200 | 200 | 31.025 | 3.794 | 12.229 | 33.791 | 28.297 | 5.554 |
| busy-wait 0 ms, re-warm 50 | 10.000 | muckle_sharp_on | 200 | 200 | 31.557 | 3.277 | 10.385 | 34.101 | 28.908 | 5.700 |
| busy-wait 0 ms, re-warm 50 | 50.000 | baseline | 200 | 200 | 0.965 | 0.413 | 42.830 | 1.612 | 0.000 | 0.981 |
| busy-wait 0 ms, re-warm 50 | 50.000 | ch_off | 200 | 200 | 112.787 | 2.495 | 2.212 | 115.238 | 110.651 | 6.277 |
| busy-wait 0 ms, re-warm 50 | 50.000 | ch_on | 200 | 200 | 112.653 | 2.207 | 1.959 | 115.081 | 110.498 | 6.450 |
| busy-wait 0 ms, re-warm 50 | 50.000 | hovelmanns_off | 200 | 200 | 112.880 | 2.730 | 2.418 | 115.327 | 110.711 | 6.367 |
| busy-wait 0 ms, re-warm 50 | 50.000 | hovelmanns_on | 200 | 200 | 112.992 | 2.702 | 2.391 | 115.531 | 110.764 | 6.330 |
| busy-wait 0 ms, re-warm 50 | 50.000 | muckle_pp_off | 200 | 200 | 112.983 | 2.602 | 2.303 | 115.100 | 110.668 | 6.415 |
| busy-wait 0 ms, re-warm 50 | 50.000 | muckle_pp_on | 200 | 200 | 113.202 | 2.625 | 2.319 | 115.489 | 110.897 | 6.516 |
| busy-wait 0 ms, re-warm 50 | 50.000 | muckle_sharp_off | 200 | 200 | 113.850 | 2.502 | 2.198 | 116.169 | 110.873 | 7.349 |
| busy-wait 0 ms, re-warm 50 | 50.000 | muckle_sharp_on | 200 | 200 | 113.822 | 2.480 | 2.179 | 115.950 | 110.903 | 7.236 |
| busy-wait 1 ms, re-warm 0 | 0.000 | baseline | 200 | 200 | 0.194 | 0.005 | 2.562 | 0.248 | 0.000 | 0.203 |
| busy-wait 1 ms, re-warm 0 | 0.000 | ch_off | 200 | 200 | 1.277 | 0.047 | 3.699 | 1.508 | 0.942 | 0.811 |
| busy-wait 1 ms, re-warm 0 | 0.000 | ch_on | 200 | 200 | 1.272 | 0.042 | 3.316 | 1.631 | 0.939 | 0.812 |
| busy-wait 1 ms, re-warm 0 | 0.000 | hovelmanns_off | 200 | 200 | 1.250 | 0.037 | 2.978 | 1.451 | 0.934 | 0.790 |
| busy-wait 1 ms, re-warm 0 | 0.000 | hovelmanns_on | 200 | 200 | 1.252 | 0.040 | 3.170 | 1.554 | 0.937 | 0.791 |
| busy-wait 1 ms, re-warm 0 | 0.000 | muckle_pp_off | 200 | 200 | 1.232 | 0.050 | 4.082 | 1.549 | 0.932 | 0.774 |
| busy-wait 1 ms, re-warm 0 | 0.000 | muckle_pp_on | 200 | 200 | 1.235 | 0.039 | 3.179 | 1.429 | 0.934 | 0.776 |
| busy-wait 1 ms, re-warm 0 | 0.000 | muckle_sharp_off | 200 | 200 | 1.384 | 0.047 | 3.385 | 1.714 | 0.935 | 0.924 |
| busy-wait 1 ms, re-warm 0 | 0.000 | muckle_sharp_on | 200 | 200 | 1.386 | 0.040 | 2.888 | 1.588 | 0.934 | 0.927 |
| busy-wait 1 ms, re-warm 0 | 10.000 | baseline | 200 | 200 | 0.773 | 0.293 | 37.894 | 1.379 | 0.000 | 0.821 |
| busy-wait 1 ms, re-warm 0 | 10.000 | ch_off | 200 | 200 | 27.245 | 1.266 | 4.647 | 29.487 | 25.619 | 3.765 |
| busy-wait 1 ms, re-warm 0 | 10.000 | ch_on | 200 | 200 | 27.229 | 1.197 | 4.395 | 29.428 | 25.676 | 3.748 |
| busy-wait 1 ms, re-warm 0 | 10.000 | hovelmanns_off | 200 | 200 | 27.151 | 0.861 | 3.172 | 29.250 | 25.673 | 3.704 |
| busy-wait 1 ms, re-warm 0 | 10.000 | hovelmanns_on | 200 | 200 | 27.178 | 0.967 | 3.558 | 29.457 | 25.756 | 3.680 |
| busy-wait 1 ms, re-warm 0 | 10.000 | muckle_pp_off | 200 | 200 | 27.281 | 1.313 | 4.813 | 29.281 | 25.789 | 3.740 |
| busy-wait 1 ms, re-warm 0 | 10.000 | muckle_pp_on | 200 | 200 | 27.235 | 1.107 | 4.066 | 29.516 | 25.764 | 3.751 |
| busy-wait 1 ms, re-warm 0 | 10.000 | muckle_sharp_off | 200 | 200 | 27.909 | 1.332 | 4.772 | 30.177 | 25.703 | 4.479 |
| busy-wait 1 ms, re-warm 0 | 10.000 | muckle_sharp_on | 200 | 200 | 28.113 | 1.600 | 5.693 | 30.538 | 25.728 | 4.574 |
| busy-wait 1 ms, re-warm 0 | 50.000 | baseline | 200 | 200 | 1.459 | 0.501 | 34.328 | 1.882 | 0.000 | 1.535 |
| busy-wait 1 ms, re-warm 0 | 50.000 | ch_off | 200 | 200 | 113.772 | 1.971 | 1.732 | 117.399 | 110.622 | 7.835 |
| busy-wait 1 ms, re-warm 0 | 50.000 | ch_on | 200 | 200 | 113.756 | 1.735 | 1.525 | 117.318 | 110.789 | 7.851 |
| busy-wait 1 ms, re-warm 0 | 50.000 | hovelmanns_off | 200 | 200 | 113.727 | 1.700 | 1.495 | 117.118 | 110.657 | 7.905 |
| busy-wait 1 ms, re-warm 0 | 50.000 | hovelmanns_on | 200 | 200 | 113.819 | 1.993 | 1.751 | 116.926 | 110.763 | 7.842 |
| busy-wait 1 ms, re-warm 0 | 50.000 | muckle_pp_off | 200 | 200 | 113.720 | 1.537 | 1.352 | 116.464 | 110.650 | 7.867 |
| busy-wait 1 ms, re-warm 0 | 50.000 | muckle_pp_on | 200 | 200 | 114.112 | 2.333 | 2.045 | 117.893 | 111.025 | 8.074 |
| busy-wait 1 ms, re-warm 0 | 50.000 | muckle_sharp_off | 200 | 200 | 115.097 | 1.743 | 1.514 | 118.457 | 110.847 | 9.075 |
| busy-wait 1 ms, re-warm 0 | 50.000 | muckle_sharp_on | 200 | 200 | 114.934 | 2.241 | 1.949 | 118.601 | 110.871 | 9.022 |
| busy-wait 1 ms, re-warm 50 | 0.000 | baseline | 200 | 200 | 0.194 | 0.005 | 2.679 | 0.204 | 0.000 | 0.203 |
| busy-wait 1 ms, re-warm 50 | 0.000 | ch_off | 200 | 200 | 1.269 | 0.032 | 2.531 | 1.305 | 0.935 | 0.807 |
| busy-wait 1 ms, re-warm 50 | 0.000 | ch_on | 200 | 200 | 1.273 | 0.029 | 2.308 | 1.314 | 0.936 | 0.813 |
| busy-wait 1 ms, re-warm 50 | 0.000 | hovelmanns_off | 200 | 200 | 1.247 | 0.030 | 2.422 | 1.281 | 0.931 | 0.790 |
| busy-wait 1 ms, re-warm 50 | 0.000 | hovelmanns_on | 200 | 200 | 1.252 | 0.037 | 2.948 | 1.288 | 0.935 | 0.789 |
| busy-wait 1 ms, re-warm 50 | 0.000 | muckle_pp_off | 200 | 200 | 1.232 | 0.033 | 2.688 | 1.267 | 0.933 | 0.771 |
| busy-wait 1 ms, re-warm 50 | 0.000 | muckle_pp_on | 200 | 200 | 1.232 | 0.033 | 2.692 | 1.273 | 0.931 | 0.773 |
| busy-wait 1 ms, re-warm 50 | 0.000 | muckle_sharp_off | 200 | 200 | 1.375 | 0.033 | 2.419 | 1.419 | 0.928 | 0.918 |
| busy-wait 1 ms, re-warm 50 | 0.000 | muckle_sharp_on | 200 | 200 | 1.384 | 0.029 | 2.113 | 1.420 | 0.929 | 0.923 |
| busy-wait 1 ms, re-warm 50 | 10.000 | baseline | 200 | 200 | 0.831 | 0.307 | 36.976 | 1.380 | 0.000 | 0.873 |
| busy-wait 1 ms, re-warm 50 | 10.000 | ch_off | 200 | 200 | 27.385 | 1.267 | 4.627 | 30.232 | 25.851 | 3.841 |
| busy-wait 1 ms, re-warm 50 | 10.000 | ch_on | 200 | 200 | 27.340 | 1.223 | 4.475 | 30.684 | 25.791 | 3.818 |
| busy-wait 1 ms, re-warm 50 | 10.000 | hovelmanns_off | 200 | 200 | 27.231 | 0.949 | 3.484 | 30.286 | 25.749 | 3.665 |
| busy-wait 1 ms, re-warm 50 | 10.000 | hovelmanns_on | 200 | 200 | 27.271 | 1.634 | 5.992 | 30.953 | 25.811 | 3.711 |
| busy-wait 1 ms, re-warm 50 | 10.000 | muckle_pp_off | 200 | 200 | 27.402 | 1.471 | 5.366 | 31.031 | 25.813 | 3.820 |
| busy-wait 1 ms, re-warm 50 | 10.000 | muckle_pp_on | 200 | 200 | 27.458 | 1.469 | 5.351 | 31.292 | 25.840 | 3.865 |
| busy-wait 1 ms, re-warm 50 | 10.000 | muckle_sharp_off | 200 | 200 | 28.015 | 1.583 | 5.650 | 31.485 | 25.721 | 4.487 |
| busy-wait 1 ms, re-warm 50 | 10.000 | muckle_sharp_on | 200 | 200 | 28.201 | 1.748 | 6.200 | 31.874 | 25.839 | 4.659 |
| busy-wait 1 ms, re-warm 50 | 50.000 | baseline | 200 | 200 | 1.332 | 0.399 | 29.949 | 1.833 | 0.000 | 1.359 |
| busy-wait 1 ms, re-warm 50 | 50.000 | ch_off | 200 | 200 | 112.036 | 3.625 | 3.236 | 115.893 | 109.645 | 6.471 |
| busy-wait 1 ms, re-warm 50 | 50.000 | ch_on | 200 | 200 | 112.058 | 3.392 | 3.027 | 115.792 | 109.537 | 6.408 |
| busy-wait 1 ms, re-warm 50 | 50.000 | hovelmanns_off | 200 | 200 | 112.260 | 3.483 | 3.103 | 115.670 | 109.795 | 6.564 |
| busy-wait 1 ms, re-warm 50 | 50.000 | hovelmanns_on | 200 | 200 | 111.931 | 3.214 | 2.871 | 116.265 | 109.343 | 6.340 |
| busy-wait 1 ms, re-warm 50 | 50.000 | muckle_pp_off | 200 | 200 | 112.831 | 3.528 | 3.127 | 116.412 | 110.034 | 6.925 |
| busy-wait 1 ms, re-warm 50 | 50.000 | muckle_pp_on | 200 | 200 | 111.698 | 3.216 | 2.879 | 116.126 | 109.418 | 6.244 |
| busy-wait 1 ms, re-warm 50 | 50.000 | muckle_sharp_off | 200 | 200 | 112.859 | 3.673 | 3.255 | 117.316 | 109.471 | 7.245 |
| busy-wait 1 ms, re-warm 50 | 50.000 | muckle_sharp_on | 200 | 200 | 112.546 | 3.132 | 2.783 | 116.992 | 109.294 | 6.981 |

## Busy-wait rule (baseline median by latency block)

| config | baseline_0ms | baseline_10ms | ratio_10_to_0 | baseline_50ms | ratio_50_to_0 |
|---|---|---|---|---|---|
| busy-wait 0 ms, re-warm 0 | 0.194 | 0.945 | 4.869 | 1.462 | 7.531 |
| busy-wait 0 ms, re-warm 50 | 0.193 | 0.898 | 4.643 | 0.965 | 4.989 |
| busy-wait 1 ms, re-warm 0 | 0.194 | 0.773 | 3.983 | 1.459 | 7.520 |
| busy-wait 1 ms, re-warm 50 | 0.194 | 0.831 | 4.285 | 1.332 | 6.863 |

## Sub-block factors (after each 5 s pause)

| config | latency_ms | block0 | after_pause_median | slowdown_vs_block0 | min | max |
|---|---|---|---|---|---|---|
| busy-wait 0 ms, re-warm 0 | 0.000 | 0.988 | 1.002 | 1.015 | 0.988 | 1.008 |
| busy-wait 0 ms, re-warm 0 | 10.000 | 1.004 | 0.999 | 0.994 | 0.997 | 1.004 |
| busy-wait 0 ms, re-warm 0 | 50.000 | 1.000 | 1.000 | 1.000 | 0.997 | 1.003 |
| busy-wait 0 ms, re-warm 50 | 0.000 | 0.975 | 1.004 | 1.030 | 0.975 | 1.008 |
| busy-wait 0 ms, re-warm 50 | 10.000 | 0.918 | 1.018 | 1.109 | 0.905 | 1.044 |
| busy-wait 0 ms, re-warm 50 | 50.000 | 0.983 | 1.002 | 1.019 | 0.983 | 1.006 |
| busy-wait 1 ms, re-warm 0 | 0.000 | 0.994 | 1.002 | 1.007 | 0.962 | 1.007 |
| busy-wait 1 ms, re-warm 0 | 10.000 | 1.002 | 0.998 | 0.996 | 0.991 | 1.007 |
| busy-wait 1 ms, re-warm 0 | 50.000 | 0.998 | 1.001 | 1.003 | 0.995 | 1.024 |
| busy-wait 1 ms, re-warm 50 | 0.000 | 0.997 | 1.000 | 1.003 | 0.992 | 1.006 |
| busy-wait 1 ms, re-warm 50 | 10.000 | 0.991 | 0.999 | 1.008 | 0.991 | 1.034 |
| busy-wait 1 ms, re-warm 50 | 50.000 | 0.989 | 1.008 | 1.020 | 0.983 | 1.016 |

## H4 preview at 200 runs per cell

| config | latency_ms | design | median_off_ms | hl_pct | ci90_low_pct | ci90_high_pct | pass_at_n200 |
|---|---|---|---|---|---|---|---|
| busy-wait 0 ms, re-warm 0 | 0.000 | clermont_henrich | 1.265 | -0.244 | -0.761 | 0.263 | True |
| busy-wait 0 ms, re-warm 0 | 0.000 | hovelmanns | 1.240 | 0.390 | -0.091 | 0.894 | True |
| busy-wait 0 ms, re-warm 0 | 0.000 | muckle_pp | 1.221 | 0.020 | -0.481 | 0.505 | True |
| busy-wait 0 ms, re-warm 0 | 0.000 | muckle_sharp | 1.362 | 0.829 | 0.364 | 1.312 | True |
| busy-wait 0 ms, re-warm 0 | 10.000 | clermont_henrich | 27.462 | 0.133 | -0.320 | 0.594 | True |
| busy-wait 0 ms, re-warm 0 | 10.000 | hovelmanns | 27.449 | -0.130 | -0.550 | 0.290 | True |
| busy-wait 0 ms, re-warm 0 | 10.000 | muckle_pp | 27.661 | 0.103 | -0.474 | 0.682 | True |
| busy-wait 0 ms, re-warm 0 | 10.000 | muckle_sharp | 28.343 | 0.253 | -0.349 | 0.868 | True |
| busy-wait 0 ms, re-warm 0 | 50.000 | clermont_henrich | 113.702 | 0.119 | -0.020 | 0.256 | True |
| busy-wait 0 ms, re-warm 0 | 50.000 | hovelmanns | 113.654 | 0.075 | -0.056 | 0.209 | True |
| busy-wait 0 ms, re-warm 0 | 50.000 | muckle_pp | 113.823 | 0.005 | -0.116 | 0.128 | True |
| busy-wait 0 ms, re-warm 0 | 50.000 | muckle_sharp | 114.897 | 0.040 | -0.096 | 0.178 | True |
| busy-wait 0 ms, re-warm 50 | 0.000 | clermont_henrich | 1.251 | 0.360 | 0.000 | 0.713 | True |
| busy-wait 0 ms, re-warm 50 | 0.000 | hovelmanns | 1.234 | 0.284 | -0.034 | 0.611 | True |
| busy-wait 0 ms, re-warm 50 | 0.000 | muckle_pp | 1.211 | 0.495 | 0.182 | 0.801 | True |
| busy-wait 0 ms, re-warm 50 | 0.000 | muckle_sharp | 1.362 | 0.061 | -0.220 | 0.352 | True |
| busy-wait 0 ms, re-warm 50 | 10.000 | clermont_henrich | 30.171 | -0.446 | -1.624 | 0.687 | True |
| busy-wait 0 ms, re-warm 50 | 10.000 | hovelmanns | 30.212 | -0.031 | -1.125 | 1.071 | True |
| busy-wait 0 ms, re-warm 50 | 10.000 | muckle_pp | 30.488 | 0.298 | -0.851 | 1.428 | True |
| busy-wait 0 ms, re-warm 50 | 10.000 | muckle_sharp | 31.025 | 0.847 | -0.231 | 1.926 | True |
| busy-wait 0 ms, re-warm 50 | 50.000 | clermont_henrich | 112.787 | -0.086 | -0.339 | 0.167 | True |
| busy-wait 0 ms, re-warm 50 | 50.000 | hovelmanns | 112.880 | 0.060 | -0.203 | 0.321 | True |
| busy-wait 0 ms, re-warm 50 | 50.000 | muckle_pp | 112.983 | 0.231 | -0.029 | 0.485 | True |
| busy-wait 0 ms, re-warm 50 | 50.000 | muckle_sharp | 113.850 | -0.085 | -0.346 | 0.173 | True |
| busy-wait 1 ms, re-warm 0 | 0.000 | clermont_henrich | 1.277 | -0.095 | -0.574 | 0.369 | True |
| busy-wait 1 ms, re-warm 0 | 0.000 | hovelmanns | 1.250 | 0.177 | -0.270 | 0.613 | True |
| busy-wait 1 ms, re-warm 0 | 0.000 | muckle_pp | 1.232 | 0.447 | -0.091 | 0.951 | True |
| busy-wait 1 ms, re-warm 0 | 0.000 | muckle_sharp | 1.384 | 0.288 | -0.142 | 0.735 | True |
| busy-wait 1 ms, re-warm 0 | 10.000 | clermont_henrich | 27.245 | -0.106 | -0.706 | 0.467 | True |
| busy-wait 1 ms, re-warm 0 | 10.000 | hovelmanns | 27.151 | 0.054 | -0.410 | 0.544 | True |
| busy-wait 1 ms, re-warm 0 | 10.000 | muckle_pp | 27.281 | -0.202 | -0.765 | 0.387 | True |
| busy-wait 1 ms, re-warm 0 | 10.000 | muckle_sharp | 27.909 | 0.256 | -0.403 | 0.904 | True |
| busy-wait 1 ms, re-warm 0 | 50.000 | clermont_henrich | 113.772 | -0.026 | -0.235 | 0.201 | True |
| busy-wait 1 ms, re-warm 0 | 50.000 | hovelmanns | 113.727 | 0.066 | -0.152 | 0.298 | True |
| busy-wait 1 ms, re-warm 0 | 50.000 | muckle_pp | 113.720 | 0.455 | 0.217 | 0.702 | True |
| busy-wait 1 ms, re-warm 0 | 50.000 | muckle_sharp | 115.097 | 0.121 | -0.116 | 0.348 | True |
| busy-wait 1 ms, re-warm 50 | 0.000 | clermont_henrich | 1.269 | 0.272 | -0.036 | 0.581 | True |
| busy-wait 1 ms, re-warm 50 | 0.000 | hovelmanns | 1.247 | 0.327 | -0.017 | 0.655 | True |
| busy-wait 1 ms, re-warm 50 | 0.000 | muckle_pp | 1.232 | 0.179 | -0.149 | 0.521 | True |
| busy-wait 1 ms, re-warm 50 | 0.000 | muckle_sharp | 1.375 | 0.379 | 0.064 | 0.688 | True |
| busy-wait 1 ms, re-warm 50 | 10.000 | clermont_henrich | 27.385 | -0.337 | -0.961 | 0.288 | True |
| busy-wait 1 ms, re-warm 50 | 10.000 | hovelmanns | 27.231 | 0.280 | -0.324 | 0.902 | True |
| busy-wait 1 ms, re-warm 50 | 10.000 | muckle_pp | 27.402 | 0.217 | -0.497 | 0.890 | True |
| busy-wait 1 ms, re-warm 50 | 10.000 | muckle_sharp | 28.015 | 1.176 | 0.418 | 1.966 | True |
| busy-wait 1 ms, re-warm 50 | 50.000 | clermont_henrich | 112.036 | 0.057 | -0.302 | 0.409 | True |
| busy-wait 1 ms, re-warm 50 | 50.000 | hovelmanns | 112.260 | -0.163 | -0.507 | 0.168 | True |
| busy-wait 1 ms, re-warm 50 | 50.000 | muckle_pp | 112.831 | -0.354 | -0.732 | -0.030 | True |
| busy-wait 1 ms, re-warm 50 | 50.000 | muckle_sharp | 112.859 | -0.414 | -0.817 | -0.023 | True |

## Joint power of the 36 TOSTs (1000 repetitions)

| config | n | joint_power_zero_shift | joint_power_pilot_shift | lowest_cell_pass_rate |
|---|---|---|---|---|
| busy-wait 0 ms, re-warm 0 | 1000 | 1.000 | 1.000 | 1.000 |
| busy-wait 0 ms, re-warm 50 | 1000 | 1.000 | 0.951 | 1.000 |
| busy-wait 1 ms, re-warm 0 | 1000 | 1.000 | 1.000 | 1.000 |
| busy-wait 1 ms, re-warm 50 | 1000 | 1.000 | 0.956 | 1.000 |

## E1 time per session (scaled from the pilot)

| latency_ms | mean_run_ms | pilot_wall_s | e1_minutes_per_session | config |
|---|---|---|---|---|
| 0.000 | 1.221 | 44.000 | 3.880 | busy-wait 0 ms, re-warm 0 |
| 10.000 | 24.854 | 98.000 | 7.616 | busy-wait 0 ms, re-warm 0 |
| 50.000 | 101.653 | 270.000 | 19.698 | busy-wait 0 ms, re-warm 0 |
| 0.000 | 1.158 | 45.000 | 3.924 | busy-wait 0 ms, re-warm 50 |
| 10.000 | 27.090 | 113.000 | 8.947 | busy-wait 0 ms, re-warm 50 |
| 50.000 | 100.644 | 307.000 | 23.213 | busy-wait 0 ms, re-warm 50 |
| 0.000 | 2.212 | 45.000 | 4.015 | busy-wait 1 ms, re-warm 0 |
| 10.000 | 25.650 | 99.000 | 7.728 | busy-wait 1 ms, re-warm 0 |
| 50.000 | 102.920 | 273.000 | 19.900 | busy-wait 1 ms, re-warm 0 |
| 0.000 | 2.175 | 46.000 | 4.093 | busy-wait 1 ms, re-warm 50 |
| 10.000 | 25.940 | 110.000 | 8.724 | busy-wait 1 ms, re-warm 50 |
| 50.000 | 101.302 | 310.000 | 23.362 | busy-wait 1 ms, re-warm 50 |

## E2 pilot

| cell | protocol | handshakes | qkd_mode | pq_mode | failed | recovery_events | recovery_median_ms | used_bits | wasted_bits | pending_bits | unaccounted_bits |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 10 kbit/s | ch_on | 73695 | 2343 | 71352 | 0 | 2343 | 1.2 | 599808 | 0 | 0 | 0 |
| 1 kbit/s | ch_on | 74635 | 234 | 74401 | 0 | 234 | 1.2 | 59904 | 0 | 0 | 0 |
| 1 kbit/s | muckle_pp_off | 78583 | 234 | 78349 | 0 | 234 | 1.4 | 59904 | 0 | 0 | 0 |
| 10 kbit/s | muckle_sharp_off | 65588 | 2343 | 63245 | 0 | 2343 | 1.6 | 599808 | 0 | 0 | 0 |
| 1 kbit/s | hovelmanns_on | 78762 | 117 | 78645 | 0 | 117 | 1.2 | 59904 | 0 | 0 | 0 |
| 10 kbit/s | hovelmanns_on | 77472 | 1171 | 76301 | 0 | 1171 | 1.2 | 599552 | 0 | 0 | 0 |
| 10 kbit/s | muckle_pp_off | 76863 | 2343 | 74520 | 0 | 2340 | 1.4 | 599808 | 0 | 0 | 0 |
| 1 kbit/s | muckle_sharp_off | 65242 | 234 | 65008 | 0 | 234 | 1.6 | 59904 | 0 | 0 | 0 |
| fault 10 kbit/s | hovelmanns_on | 77550 | 1112 | 76379 | 59 | 1171 | 1.3 | 569344 | 30208 | 30208 | 0 |
| fault 10 kbit/s | ch_on | 72975 | 2231 | 70632 | 112 | 2343 | 1.3 | 571136 | 28672 | 28672 | 0 |
| fault 10 kbit/s | muckle_pp_off | 76967 | 2205 | 74624 | 138 | 2343 | 1.4 | 564480 | 35328 | 35328 | 0 |
| fault 10 kbit/s | muckle_sharp_off | 64150 | 2216 | 61807 | 127 | 2343 | 1.7 | 567296 | 32512 | 32512 | 0 |

## E2 time (scaled from the pilot)

| part | cells | hours | overhead_s_per_cell |
|---|---|---|---|
| main: 4 designs x 2 refills x 30 replicates | 240 | 4.04 | 0.62 |
| fault cell: 4 designs x 10 replicates | 40 | 0.67 | 0.62 |
| fault cell: 4 designs x 30 replicates | 120 | 2.02 | 0.62 |

## Wall times (pilot log)

| step | wall_s |
|---|---|
| E1 pilot: 0 ms, busy-wait 0 ms, re-warm 0 | 44 |
| E1 pilot: 0 ms, busy-wait 1 ms, re-warm 0 | 45 |
| E1 pilot: 0 ms, busy-wait 0 ms, re-warm 50 | 45 |
| E1 pilot: 0 ms, busy-wait 1 ms, re-warm 50 | 46 |
| E1 pilot: 10 ms, busy-wait 1 ms, re-warm 0 | 99 |
| E1 pilot: 10 ms, busy-wait 0 ms, re-warm 50 | 113 |
| E1 pilot: 10 ms, busy-wait 1 ms, re-warm 50 | 110 |
| E1 pilot: 10 ms, busy-wait 0 ms, re-warm 0 | 98 |
| E1 pilot: 50 ms, busy-wait 0 ms, re-warm 50 | 307 |
| E1 pilot: 50 ms, busy-wait 1 ms, re-warm 50 | 310 |
| E1 pilot: 50 ms, busy-wait 0 ms, re-warm 0 | 270 |
| E1 pilot: 50 ms, busy-wait 1 ms, re-warm 0 | 273 |
| E2 pilot: 10 and 1 kbit/s | 485 |
| E2 fault cell: 10 kbit/s, 5% injected failures | 242 |
