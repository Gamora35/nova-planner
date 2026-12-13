# Upgrades

Made 2026-12-13 12:19. Lines 252 on planned again (lines before it kept as they were).
Made by a parallel run (9 cores) of the same planner, not by nsa.py upgrades: after each pick only the leading candidates were valued again (the rest kept their last value), so late lines may differ a little from the exact run. Same data as the run started 10:24 (this morning's plan applied, live_class_counts on). Lines 252 on: planned again without the switch of Dzta'madr's Rothko GRG (the user, Dec 13).
Budget: 301,000 Fluid, 21,770 Hyperfluid, 241,000 Cube Fiber, 9,780 Hypercube, 840 weapon alloy, 534 engine alloy, 1,080 unit alloy, 1,070 armor alloy, 199 common alloy.
Hull level-ups (not those bundled with items) favour the hulls that stand high in out/ship_ranks.json (gain counted x2.00 Crescent, x1.71 Mycenae, x1.26 Dzta'madr, x0.67 Mechanical, x0.58 Sceptrum Lv33, x0.32 Pyxis, x0.20 Kthaw'keth Lv70, x0.20 Kthaw'keth Lv32); item level-ups and fits go by the fleet gain alone, and the gains shown are the real ones.

In buying order. Each line: what it adds to its own fleet, its cost, then the running totals. Once you have done some in the game, `python nsa.py apply-upgrades 1-5` (their numbers) writes them into the data.

1. Dogoda Lv31 Ciza NA 10 from spare, for Oberon NA 10 (fit): Fleet 5 +0.14% (free). Running total nothing spent; Fleet 5 +0.1%.
2. Kthaw'keth Lv32 Teak AMS 10 from spare, for Callisto AMS 11 (fit): Fleet 3 +0.08% (free). Running total nothing spent; Fleet 3 +0.1%, Fleet 5 +0.1%.
3. Nebula Lv31 Callisto AMS 11 from spare, for Callisto AMS 10 (fit): Fleet 4 +0.07% (free). Running total nothing spent; Fleet 3 +0.1%, Fleet 4 +0.1%, Fleet 5 +0.1%.
4. Gloon Lv44 Umbriel AM 10 from spare, for Miranda AM 10 (fit): Fleet 4 +0.03% (free). Running total nothing spent; Fleet 3 +0.1%, Fleet 4 +0.1%, Fleet 5 +0.1%.
5. Nebula Lv30 Callisto AMS 11 from Kthaw'keth Lv32, for Callisto AMS 10 (fit): Fleet 5 +0.03% (free). Running total nothing spent; Fleet 3 +0.1%, Fleet 4 +0.1%, Fleet 5 +0.2%.
6. Antu'valu Triton NA 10 from spare, for Lelia NA 10 (fit): Fleet 4 +0.02% (free). Running total nothing spent; Fleet 3 +0.1%, Fleet 4 +0.1%, Fleet 5 +0.2%.
7. Tigris Lv30 Lelia NA 10 from Antu'valu, for Triton NA 10 (fit): Fleet 5 +0.17% (free). Running total nothing spent; Fleet 3 +0.1%, Fleet 4 +0.1%, Fleet 5 +0.3%.
8. Puck Lv35 Enceladus CG 10 from spare, for Dione CG 10 (fit): Fleet 5 +0.02% (free). Running total nothing spent; Fleet 3 +0.1%, Fleet 4 +0.1%, Fleet 5 +0.4%.
11. Athena Dione CG 10 from Puck Lv35, for Enceladus CG 10 (fit): Fleet 4 +0.03% (free). Running total nothing spent; Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.4%.
12. Puck Lv35 Enceladus CG 10 from Athena, for Dione CG 10 (fit): Fleet 5 +0.02% (free). Running total nothing spent; Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.4%.
11. Athena Dione CG 10 from Puck Lv35, for Enceladus CG 10 (fit): Fleet 4 +0.03% (free). Running total nothing spent; Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.4%.
12. Puck Lv35 Enceladus CG 10 from Athena, for Dione CG 10 (fit): Fleet 5 +0.02% (free). Running total nothing spent; Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.4%.
13. Ophion Lv43 Dione CG 10 from Puck Lv35, for Enceladus CG 10 (fit): Fleet 3 +0.03% (free). Running total nothing spent; Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.4%.
14. Vida Lv30 #2 Bevo NA 10 from spare, for Atlas NA 10 (fit): Fleet 5 +0.01% (free). Running total nothing spent; Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.4%.
15. Tigris Lv30 Atlas NA 10 from Vida Lv30 #2, for Bevo NA 10 (fit): Fleet 5 +0.07% (free). Running total nothing spent; Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
16. Lam Lv30 #2 Triton NA 10 from spare, for Lelia NA 10 (fit): Fleet 4 +0.01% (free). Running total nothing spent; Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
17. Gloon Lv44 Matergabia NA 10 from spare, for Kupala NA 10 (fit): Fleet 4 +0.01% (free). Running total nothing spent; Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
18. Tigris Lv30 Kupala NA 10 from spare, for Matergabia NA 10 (fit): Fleet 5 +0.01% (free). Running total nothing spent; Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
19. Nebula Lv30 Bevo NA 10 from spare, for Atlas NA 10 (fit): Fleet 5 +0.00% (free). Running total nothing spent; Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
20. Tigris Lv30 Atlas NA 10 from Nebula Lv30, for Bevo NA 10 (fit): Fleet 5 +0.06% (free). Running total nothing spent; Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
21. Tigris Lv30 Kupala NA 10 from Gloon Lv44, for Matergabia NA 10 (fit): Fleet 5 +0.00% (free). Running total nothing spent; Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
22. Undead Zeus Pollock GRG 29 → 30 (score 125): Fleet 1 +0.13% (1,378 Fluid, 294 Hyperfluid) [package Undead Zeus: weapons to the top]. Running total 1,378 Fluid, 294 Hyperfluid; Fleet 1 +0.1%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
23. Undead Zeus Pollock GRG 29 → 30 (score 125): Fleet 1 +0.13% (1,378 Fluid, 294 Hyperfluid) [package Undead Zeus: weapons to the top]. Running total 2,756 Fluid, 588 Hyperfluid; Fleet 1 +0.3%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
24. Undead Zeus Rothko GRG 27 → 30 (score 125): Fleet 1 +0.74% (8,052 Fluid, 1,746 Hyperfluid) [package Undead Zeus: weapons to the top]. Running total 10,808 Fluid, 2,334 Hyperfluid; Fleet 1 +1.0%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
25. Undead Zeus Rothko GRG 27 → 30 (score 125): Fleet 1 +0.79% (8,052 Fluid, 1,746 Hyperfluid) [package Undead Zeus: weapons to the top]. Running total 18,860 Fluid, 4,080 Hyperfluid; Fleet 1 +1.8%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
26. Pyxis Pollock GRG 13 → 14 (score 125): Fleet 1 +0.07% (680 Fluid, 169 Hyperfluid). Running total 19,540 Fluid, 4,249 Hyperfluid; Fleet 1 +1.9%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
27. Undead Zeus Dorado FC 14 → 15 (score 100): Fleet 1 +0.13% (1,040 Fluid, 342 Hyperfluid). Running total 20,580 Fluid, 4,591 Hyperfluid; Fleet 1 +2.0%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
28. Pyxis Pollock GRG 13 → 14 (score 125): Fleet 1 +0.07% (680 Fluid, 169 Hyperfluid). Running total 21,260 Fluid, 4,760 Hyperfluid; Fleet 1 +2.1%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
29. Pyxis Pollock GRG 13 → 14 (score 125): Fleet 1 +0.07% (680 Fluid, 169 Hyperfluid). Running total 21,940 Fluid, 4,929 Hyperfluid; Fleet 1 +2.1%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
30. Pyxis Pollock GRG 13 → 14 (score 125): Fleet 1 +0.07% (680 Fluid, 169 Hyperfluid). Running total 22,620 Fluid, 5,098 Hyperfluid; Fleet 1 +2.2%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
31. Undead Zeus Lynx FC 17 → 18 (score 80): Fleet 1 +0.02% (191 Fluid, 63 Hyperfluid). Running total 22,811 Fluid, 5,161 Hyperfluid; Fleet 1 +2.2%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
32. Argo Lv80 #1 Lupus FC 14 → 15 (score 100): Fleet 1 +0.06% (521 Fluid, 171 Hyperfluid). Running total 23,332 Fluid, 5,332 Hyperfluid; Fleet 1 +2.3%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
33. Undead Zeus Lynx FC 18 → 19 (score 80): Fleet 1 +0.02% (203 Fluid, 64 Hyperfluid). Running total 23,535 Fluid, 5,396 Hyperfluid; Fleet 1 +2.3%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
34. Pyxis Pollock GRG 14 → 15 (score 125): Fleet 1 +0.07% (736 Fluid, 205 Hyperfluid). Running total 24,271 Fluid, 5,601 Hyperfluid; Fleet 1 +2.4%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
35. Pyxis Pollock GRG 14 → 15 (score 125): Fleet 1 +0.07% (736 Fluid, 205 Hyperfluid). Running total 25,007 Fluid, 5,806 Hyperfluid; Fleet 1 +2.5%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
36. Pyxis Pollock GRG 14 → 15 (score 125): Fleet 1 +0.07% (736 Fluid, 205 Hyperfluid). Running total 25,743 Fluid, 6,011 Hyperfluid; Fleet 1 +2.5%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
37. Pyxis Lupus FC 11 → 12 (score 100): Fleet 1 +0.03% (416 Fluid, 90 Hyperfluid). Running total 26,159 Fluid, 6,101 Hyperfluid; Fleet 1 +2.6%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
38. Pyxis Pollock GRG 14 → 15 (score 125): Fleet 1 +0.07% (736 Fluid, 205 Hyperfluid). Running total 26,895 Fluid, 6,306 Hyperfluid; Fleet 1 +2.6%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
39. Undead Zeus Lynx FC 19 → 20 (score 80): Fleet 1 +0.02% (215 Fluid, 66 Hyperfluid). Running total 27,110 Fluid, 6,372 Hyperfluid; Fleet 1 +2.7%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
40. Undead Zeus Lynx FC 19 → 20 (score 80): Fleet 1 +0.02% (215 Fluid, 66 Hyperfluid). Running total 27,325 Fluid, 6,438 Hyperfluid; Fleet 1 +2.7%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
41. Undead Zeus Dorado FC 15 → 16 (score 100): Fleet 1 +0.13% (1,110 Fluid, 400 Hyperfluid). Running total 28,435 Fluid, 6,838 Hyperfluid; Fleet 1 +2.8%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
42. Pyxis Rouault GRG 15 → 16 (score 125): Fleet 1 +0.02% (237 Fluid, 72 Hyperfluid). Running total 28,672 Fluid, 6,910 Hyperfluid; Fleet 1 +2.8%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
43. Undead Zeus Lynx FC 20 → 21 (score 80): Fleet 1 +0.02% (222 Fluid, 67 Hyperfluid). Running total 28,894 Fluid, 6,977 Hyperfluid; Fleet 1 +2.9%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
44. Undead Zeus Lynx FC 20 → 21 (score 80): Fleet 1 +0.02% (222 Fluid, 67 Hyperfluid). Running total 29,116 Fluid, 7,044 Hyperfluid; Fleet 1 +2.9%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
45. Undead Zeus Delonix FC 25 → 26 (score 125): Fleet 1 +0.09% (1,240 Fluid, 282 Hyperfluid). Running total 30,356 Fluid, 7,326 Hyperfluid; Fleet 1 +3.0%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
46. Undead Zeus Lynx FC 21 → 22 (score 80): Fleet 1 +0.02% (230 Fluid, 68 Hyperfluid). Running total 30,586 Fluid, 7,394 Hyperfluid; Fleet 1 +3.0%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
47. Undead Zeus Lynx FC 21 → 22 (score 80): Fleet 1 +0.02% (230 Fluid, 68 Hyperfluid). Running total 30,816 Fluid, 7,462 Hyperfluid; Fleet 1 +3.0%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
48. Undead Zeus Dorado FC 16 → 17 (score 100): Fleet 1 +0.12% (1,190 Fluid, 410 Hyperfluid). Running total 32,006 Fluid, 7,872 Hyperfluid; Fleet 1 +3.2%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
49. Undead Zeus Lynx FC 22 → 23 (score 80): Fleet 1 +0.02% (237 Fluid, 68 Hyperfluid). Running total 32,243 Fluid, 7,940 Hyperfluid; Fleet 1 +3.2%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
50. Undead Zeus Lynx FC 22 → 23 (score 80): Fleet 1 +0.02% (237 Fluid, 68 Hyperfluid). Running total 32,480 Fluid, 8,008 Hyperfluid; Fleet 1 +3.2%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
51. Pyxis Rouault GRG 16 → 17 (score 125): Fleet 1 +0.02% (255 Fluid, 74 Hyperfluid). Running total 32,735 Fluid, 8,082 Hyperfluid; Fleet 1 +3.2%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
52. Crescent Hicks AM 10 → 11 (score 125): Fleet 1 +0.02% (529 Fluid, 75 Hyperfluid). Running total 33,264 Fluid, 8,157 Hyperfluid; Fleet 1 +3.2%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
53. Pyxis Feininger PE 13 → 18 (score 125): Fleet 1 -0.85% (3,962 Fluid, 1,112 Hyperfluid) [package Pyxis: items +5]. Running total 37,226 Fluid, 9,269 Hyperfluid; Fleet 1 +2.4%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
54. Pyxis Pollock GRG 15 → 20 (score 125): Fleet 1 +0.39% (4,514 Fluid, 1,260 Hyperfluid) [package Pyxis: items +5]. Running total 41,740 Fluid, 10,529 Hyperfluid; Fleet 1 +2.8%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
55. Pyxis Pollock GRG 15 → 20 (score 125): Fleet 1 +0.40% (4,514 Fluid, 1,260 Hyperfluid) [package Pyxis: items +5]. Running total 46,254 Fluid, 11,789 Hyperfluid; Fleet 1 +3.2%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
56. Pyxis Pollock GRG 15 → 20 (score 125): Fleet 1 +0.42% (4,514 Fluid, 1,260 Hyperfluid) [package Pyxis: items +5]. Running total 50,768 Fluid, 13,049 Hyperfluid; Fleet 1 +3.6%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
57. Pyxis Pollock GRG 15 → 20 (score 125): Fleet 1 +0.46% (4,514 Fluid, 1,260 Hyperfluid) [package Pyxis: items +5]. Running total 55,282 Fluid, 14,309 Hyperfluid; Fleet 1 +4.1%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
58. Pyxis Rouault GRG 17 → 22 (score 125): Fleet 1 +0.18% (1,511 Fluid, 393 Hyperfluid) [package Pyxis: items +5]. Running total 56,793 Fluid, 14,702 Hyperfluid; Fleet 1 +4.3%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
59. Pyxis Ginzburg QA 21 → 26 (score 125): Fleet 1 +0.08% (5,826 Fluid, 1,380 Hyperfluid) [package Pyxis: items +5]. Running total 62,619 Fluid, 16,082 Hyperfluid; Fleet 1 +4.4%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
60. Pyxis White Elm QA 26 → 30 (score 125): Fleet 1 +0.03% (1,602 Fluid, 347 Hyperfluid) [package Pyxis: items +5]. Running total 64,221 Fluid, 16,429 Hyperfluid; Fleet 1 +4.4%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
61. Pyxis White Elm QA 19 → 24 (score 125): Fleet 1 +0.01% (1,640 Fluid, 405 Hyperfluid) [package Pyxis: items +5]. Running total 65,861 Fluid, 16,834 Hyperfluid; Fleet 1 +4.4%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
62. Pyxis Ficus ALS 15 → 20 (score 125): Fleet 1 +0.00% (1,360 Fluid, 378 Hyperfluid) [package Pyxis: items +5]. Running total 67,221 Fluid, 17,212 Hyperfluid; Fleet 1 +4.4%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
63. Pyxis Lupus FC 12 → 17 (score 100): Fleet 1 +0.27% (2,610 Fluid, 831 Hyperfluid) [package Pyxis: items +5]. Running total 69,831 Fluid, 18,043 Hyperfluid; Fleet 1 +4.7%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
64. Pyxis Rouault GRG 22 → 29 (score 125): Fleet 1 +0.24% (2,610 Fluid, 593 Hyperfluid). Running total 72,441 Fluid, 18,636 Hyperfluid; Fleet 1 +4.9%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
65. Pyxis Pollock GRG 20 → 21 (score 125): Fleet 1 +0.10% (1,050 Fluid, 267 Hyperfluid). Running total 73,491 Fluid, 18,903 Hyperfluid; Fleet 1 +5.0%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
66. Pyxis Pollock GRG 20 → 21 (score 125): Fleet 1 +0.10% (1,050 Fluid, 267 Hyperfluid). Running total 74,541 Fluid, 19,170 Hyperfluid; Fleet 1 +5.1%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
67. Pyxis Pollock GRG 20 → 21 (score 125): Fleet 1 +0.10% (1,050 Fluid, 267 Hyperfluid). Running total 75,591 Fluid, 19,437 Hyperfluid; Fleet 1 +5.2%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
68. Pyxis Pollock GRG 20 → 22 (score 125): Fleet 1 +0.20% (2,140 Fluid, 537 Hyperfluid). Running total 77,731 Fluid, 19,974 Hyperfluid; Fleet 1 +5.4%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
69. Pyxis Rouault GRG 29 → 30 (score 125): Fleet 1 +0.03% (417 Fluid, 88 Hyperfluid). Running total 78,148 Fluid, 20,062 Hyperfluid; Fleet 1 +5.5%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
70. Pyxis Pollock GRG 21 → 22 (score 125): Fleet 1 +0.10% (1,090 Fluid, 270 Hyperfluid). Running total 79,238 Fluid, 20,332 Hyperfluid; Fleet 1 +5.6%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
71. Pyxis Pollock GRG 21 → 22 (score 125): Fleet 1 +0.10% (1,090 Fluid, 270 Hyperfluid). Running total 80,328 Fluid, 20,602 Hyperfluid; Fleet 1 +5.7%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
72. Pyxis Pollock GRG 21 → 23 (score 125): Fleet 1 +0.20% (2,218 Fluid, 543 Hyperfluid). Running total 82,546 Fluid, 21,145 Hyperfluid; Fleet 1 +5.9%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
73. Pyxis Pollock GRG 22 → 23 (score 125): Fleet 1 +0.10% (1,128 Fluid, 273 Hyperfluid). Running total 83,674 Fluid, 21,418 Hyperfluid; Fleet 1 +6.0%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
74. Pyxis Pollock GRG 22 → 23 (score 125): Fleet 1 +0.07% (1,128 Fluid, 273 Hyperfluid). Running total 84,802 Fluid, 21,691 Hyperfluid; Fleet 1 +6.1%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
75. Dzta'madr 64 → 70: Fleet 1 +1.11% (5,479 Cube Fiber, 1,474 Hypercube). Running total 84,802 Fluid, 21,691 Hyperfluid, 5,479 Cube Fiber, 1,474 Hypercube; Fleet 1 +7.3%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
76. Pyxis Lupus FC 17 → Delonix FC 14 (convert): Fleet 1 +0.12% (90 unit alloy, 458 Fluid back, 517 Hyperfluid back). Running total 84,344 Fluid, 21,174 Hyperfluid, 5,479 Cube Fiber, 1,474 Hypercube, 90 unit alloy; Fleet 1 +7.4%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
77. Pyxis Delonix FC 14 → 15 (score 125): Fleet 1 +0.06% (736 Fluid, 205 Hyperfluid). Running total 85,080 Fluid, 21,379 Hyperfluid, 5,479 Cube Fiber, 1,474 Hypercube, 90 unit alloy; Fleet 1 +7.5%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
78. Pyxis Pollock GRG 22 → 23 (score 125): Fleet 1 +0.07% (1,128 Fluid, 273 Hyperfluid). Running total 86,208 Fluid, 21,652 Hyperfluid, 5,479 Cube Fiber, 1,474 Hypercube, 90 unit alloy; Fleet 1 +7.5%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
79. Crescent Styx AKS 10 → 11 (score 100): Fleet 1 +0.01% (376 Fluid, 75 Hyperfluid). Running total 86,584 Fluid, 21,727 Hyperfluid, 5,479 Cube Fiber, 1,474 Hypercube, 90 unit alloy; Fleet 1 +7.5%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
80. Crescent 70 → 75: Fleet 1 +0.15% (10,153 Cube Fiber, 2,485 Hypercube). Running total 86,584 Fluid, 21,727 Hyperfluid, 15,632 Cube Fiber, 3,959 Hypercube, 90 unit alloy; Fleet 1 +7.7%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
81. Kthaw'keth Lv70 Gemini GRG 12 → Pollock GRG 10 (convert): Fleet 1 +0.08% (90 weapon alloy, 264 Fluid back, 165 Hyperfluid back). Running total 86,320 Fluid, 21,562 Hyperfluid, 15,632 Cube Fiber, 3,959 Hypercube, 90 unit alloy, 90 weapon alloy; Fleet 1 +7.8%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
82. Kthaw'keth Lv70 Pollock GRG 10 → 12 (score 125): Fleet 1 +0.03% (1,109 Fluid, 175 Hyperfluid). Running total 87,429 Fluid, 21,737 Hyperfluid, 15,632 Cube Fiber, 3,959 Hypercube, 90 unit alloy, 90 weapon alloy; Fleet 1 +7.8%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
83. Mechanical Iapetus GRG 12 → Tatlin GRG 10 (convert): Fleet 1 +0.12% (150 weapon alloy, 528 Fluid back, 330 Hyperfluid back). Running total 86,901 Fluid, 21,407 Hyperfluid, 15,632 Cube Fiber, 3,959 Hypercube, 90 unit alloy, 240 weapon alloy; Fleet 1 +8.0%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
84. Pyxis Pollock GRG 23 → 24 (score 125): Fleet 1 +0.07% (1,165 Fluid, 276 Hyperfluid). Running total 88,066 Fluid, 21,683 Hyperfluid, 15,632 Cube Fiber, 3,959 Hypercube, 90 unit alloy, 240 weapon alloy; Fleet 1 +8.0%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
85. Kthaw'keth Lv70 Triangulum Australe AE 10 → 11 (score 110): Fleet 1 +0.01% (529 Fluid, 75 Hyperfluid). Running total 88,595 Fluid, 21,758 Hyperfluid, 15,632 Cube Fiber, 3,959 Hypercube, 90 unit alloy, 240 weapon alloy; Fleet 1 +8.1%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
86. Kthaw'keth Lv70 Canes Venatici GRG 12 → Rothko GRG 10 (convert): Fleet 1 +0.12% (150 weapon alloy, 528 Fluid back, 330 Hyperfluid back). Running total 88,067 Fluid, 21,428 Hyperfluid, 15,632 Cube Fiber, 3,959 Hypercube, 90 unit alloy, 390 weapon alloy; Fleet 1 +8.2%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
87. Pyxis Pollock GRG 24 → 25 (score 125): Fleet 1 +0.08% (1,203 Fluid, 279 Hyperfluid). Running total 89,270 Fluid, 21,707 Hyperfluid, 15,632 Cube Fiber, 3,959 Hypercube, 90 unit alloy, 390 weapon alloy; Fleet 1 +8.3%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
88. Mechanical 60 → 65: Fleet 1 +0.15% (3,709 Cube Fiber, 993 Hypercube). Running total 89,270 Fluid, 21,707 Hyperfluid, 19,341 Cube Fiber, 4,952 Hypercube, 90 unit alloy, 390 weapon alloy; Fleet 1 +8.4%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
89. Mechanical Capricornus GRG 10 → Pollock GRG 8 (convert): Fleet 1 +0.07% (90 weapon alloy, 402 Fluid back). Running total 88,868 Fluid, 21,707 Hyperfluid, 19,341 Cube Fiber, 4,952 Hypercube, 90 unit alloy, 480 weapon alloy; Fleet 1 +8.5%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
90. Mechanical Pollock GRG 8 → 10 (score 125): Fleet 1 +0.04% (930 Fluid). Running total 89,798 Fluid, 21,707 Hyperfluid, 19,341 Cube Fiber, 4,952 Hypercube, 90 unit alloy, 480 weapon alloy; Fleet 1 +8.6%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
91. Mechanical 65 → 76: Fleet 1 +2.47% (13,144 Cube Fiber, 3,303 Hypercube). Running total 89,798 Fluid, 21,707 Hyperfluid, 32,485 Cube Fiber, 8,255 Hypercube, 90 unit alloy, 480 weapon alloy; Fleet 1 +11.2%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
92. Dzta'madr Elderberry QA 13 → 14 (score 125): Fleet 1 +0.01% (204 Fluid, 50 Hyperfluid). Running total 90,002 Fluid, 21,757 Hyperfluid, 32,485 Cube Fiber, 8,255 Hypercube, 90 unit alloy, 480 weapon alloy; Fleet 1 +11.2%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
93. Kthaw'keth Lv70 Horrgus QA 17 → Schlemmer QA 14 (convert): Fleet 1 +0.29% (150 armor alloy, 922 Fluid back, 1,034 Hyperfluid back). Running total 89,080 Fluid, 20,723 Hyperfluid, 32,485 Cube Fiber, 8,255 Hypercube, 90 unit alloy, 480 weapon alloy, 150 armor alloy; Fleet 1 +11.6%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
94. Pyxis Pollock GRG 25 → 26 (score 125): Fleet 1 +0.09% (1,240 Fluid, 282 Hyperfluid). Running total 90,320 Fluid, 21,005 Hyperfluid, 32,485 Cube Fiber, 8,255 Hypercube, 90 unit alloy, 480 weapon alloy, 150 armor alloy; Fleet 1 +11.7%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
95. Pyxis Pollock GRG 23 → 24 (score 125): Fleet 1 +0.07% (1,165 Fluid, 276 Hyperfluid). Running total 91,485 Fluid, 21,281 Hyperfluid, 32,485 Cube Fiber, 8,255 Hypercube, 90 unit alloy, 480 weapon alloy, 150 armor alloy; Fleet 1 +11.8%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
96. Pyxis Pollock GRG 23 → 24 (score 125): Fleet 1 +0.07% (1,165 Fluid, 276 Hyperfluid). Running total 92,650 Fluid, 21,557 Hyperfluid, 32,485 Cube Fiber, 8,255 Hypercube, 90 unit alloy, 480 weapon alloy, 150 armor alloy; Fleet 1 +11.8%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
97. Mechanical Tatlin GRG 10 → 11 (score 125): Fleet 1 +0.03% (1,060 Fluid, 150 Hyperfluid). Running total 93,710 Fluid, 21,707 Hyperfluid, 32,485 Cube Fiber, 8,255 Hypercube, 90 unit alloy, 480 weapon alloy, 150 armor alloy; Fleet 1 +11.9%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
98. Argo Lv80 #1 Coma AE 20 → Feininger PE 17 (convert): Fleet 1 +0.20% (180 engine alloy, 109 Fluid back, 471 Hyperfluid back). Running total 93,601 Fluid, 21,236 Hyperfluid, 32,485 Cube Fiber, 8,255 Hypercube, 90 unit alloy, 480 weapon alloy, 150 armor alloy, 180 engine alloy; Fleet 1 +12.1%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
99. Pyxis Pollock GRG 23 → 24 (score 125): Fleet 1 +0.07% (1,165 Fluid, 276 Hyperfluid). Running total 94,766 Fluid, 21,512 Hyperfluid, 32,485 Cube Fiber, 8,255 Hypercube, 90 unit alloy, 480 weapon alloy, 150 armor alloy, 180 engine alloy; Fleet 1 +12.2%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
100. Pyxis Delonix FC 15 → 16 (score 125): Fleet 1 +0.05% (791 Fluid, 240 Hyperfluid). Running total 95,557 Fluid, 21,752 Hyperfluid, 32,485 Cube Fiber, 8,255 Hypercube, 90 unit alloy, 480 weapon alloy, 150 armor alloy, 180 engine alloy; Fleet 1 +12.2%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
101. Argo Lv80 #1 Lupus FC 15 → Delonix FC 12 (convert): Fleet 1 +0.13% (90 unit alloy, 613 Fluid back, 416 Hyperfluid back). Running total 94,944 Fluid, 21,336 Hyperfluid, 32,485 Cube Fiber, 8,255 Hypercube, 180 unit alloy, 480 weapon alloy, 150 armor alloy, 180 engine alloy; Fleet 1 +12.4%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
102. Argo Lv80 #1 Delonix FC 12 → 14 (score 125): Fleet 1 +0.14% (1,307 Fluid, 304 Hyperfluid). Running total 96,251 Fluid, 21,640 Hyperfluid, 32,485 Cube Fiber, 8,255 Hypercube, 180 unit alloy, 480 weapon alloy, 150 armor alloy, 180 engine alloy; Fleet 1 +12.5%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
103. Argo Lv80 #1 Hydra QA 25 → Chirico QA 21 (convert): Fleet 1 +0.11% (90 armor alloy, 136 Fluid back, 569 Hyperfluid back). Running total 96,115 Fluid, 21,071 Hyperfluid, 32,485 Cube Fiber, 8,255 Hypercube, 180 unit alloy, 480 weapon alloy, 240 armor alloy, 180 engine alloy; Fleet 1 +12.7%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
104. Argo Lv80 #1 Delonix FC 14 → 15 (score 125): Fleet 1 +0.07% (736 Fluid, 205 Hyperfluid). Running total 96,851 Fluid, 21,276 Hyperfluid, 32,485 Cube Fiber, 8,255 Hypercube, 180 unit alloy, 480 weapon alloy, 240 armor alloy, 180 engine alloy; Fleet 1 +12.7%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
105. Pyxis Pollock GRG 24 → 25 (score 125): Fleet 1 +0.07% (1,203 Fluid, 279 Hyperfluid). Running total 98,054 Fluid, 21,555 Hyperfluid, 32,485 Cube Fiber, 8,255 Hypercube, 180 unit alloy, 480 weapon alloy, 240 armor alloy, 180 engine alloy; Fleet 1 +12.8%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
106. Kthaw'keth Lv70 Rothko GRG 10 → 11 (score 125): Fleet 1 +0.02% (1,060 Fluid, 150 Hyperfluid). Running total 99,114 Fluid, 21,705 Hyperfluid, 32,485 Cube Fiber, 8,255 Hypercube, 180 unit alloy, 480 weapon alloy, 240 armor alloy, 180 engine alloy; Fleet 1 +12.8%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
107. Dzta'madr Capricornus GRG 14 → Pollock GRG 12 (convert): Fleet 1 +0.06% (90 weapon alloy, 92 Fluid back, 245 Hyperfluid back). Running total 99,022 Fluid, 21,460 Hyperfluid, 32,485 Cube Fiber, 8,255 Hypercube, 180 unit alloy, 570 weapon alloy, 240 armor alloy, 180 engine alloy; Fleet 1 +12.9%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
108. Pyxis Pollock GRG 24 → 25 (score 125): Fleet 1 +0.07% (1,203 Fluid, 279 Hyperfluid). Running total 100,225 Fluid, 21,739 Hyperfluid, 32,485 Cube Fiber, 8,255 Hypercube, 180 unit alloy, 570 weapon alloy, 240 armor alloy, 180 engine alloy; Fleet 1 +13.0%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
109. Dzta'madr Canes Venatici GRG 12 → Rothko GRG 10 (convert): Fleet 1 +0.09% (150 weapon alloy, 528 Fluid back, 330 Hyperfluid back). Running total 99,697 Fluid, 21,409 Hyperfluid, 32,485 Cube Fiber, 8,255 Hypercube, 180 unit alloy, 720 weapon alloy, 240 armor alloy, 180 engine alloy; Fleet 1 +13.1%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
110. Pyxis Pollock GRG 24 → 25 (score 125): Fleet 1 +0.07% (1,203 Fluid, 279 Hyperfluid). Running total 100,900 Fluid, 21,688 Hyperfluid, 32,485 Cube Fiber, 8,255 Hypercube, 180 unit alloy, 720 weapon alloy, 240 armor alloy, 180 engine alloy; Fleet 1 +13.2%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
111. Dzta'madr Canes Venatici GRG 12 → Rothko GRG 10 (convert): Fleet 1 +0.09% (150 weapon alloy, 528 Fluid back, 330 Hyperfluid back). Running total 100,372 Fluid, 21,358 Hyperfluid, 32,485 Cube Fiber, 8,255 Hypercube, 180 unit alloy, 870 weapon alloy, 240 armor alloy, 180 engine alloy; Fleet 1 +13.3%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
112. Pyxis Delonix FC 16 → 17 (score 125): Fleet 1 +0.06% (850 Fluid, 246 Hyperfluid). Running total 101,222 Fluid, 21,604 Hyperfluid, 32,485 Cube Fiber, 8,255 Hypercube, 180 unit alloy, 870 weapon alloy, 240 armor alloy, 180 engine alloy; Fleet 1 +13.3%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
113. Dzta'madr Rothko GRG 10 → 11 (score 125): Fleet 1 +0.02% (1,060 Fluid, 150 Hyperfluid). Running total 102,282 Fluid, 21,754 Hyperfluid, 32,485 Cube Fiber, 8,255 Hypercube, 180 unit alloy, 870 weapon alloy, 240 armor alloy, 180 engine alloy; Fleet 1 +13.4%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
114. Pyxis 75 → 80: Fleet 1 +0.14% (5,648 Cube Fiber, 1,264 Hypercube). Running total 102,282 Fluid, 21,754 Hyperfluid, 38,133 Cube Fiber, 9,519 Hypercube, 180 unit alloy, 870 weapon alloy, 240 armor alloy, 180 engine alloy; Fleet 1 +13.5%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
115. Mechanical Dorado FC 10 → Cedar FC 8 (convert): Fleet 1 +0.03% (150 unit alloy, 804 Fluid back). Running total 101,478 Fluid, 21,754 Hyperfluid, 38,133 Cube Fiber, 9,519 Hypercube, 330 unit alloy, 870 weapon alloy, 240 armor alloy, 180 engine alloy; Fleet 1 +13.6%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
116. Mechanical Cedar FC 8 → 10 (score 125): Fleet 1 +0.03% (1,860 Fluid). Running total 103,338 Fluid, 21,754 Hyperfluid, 38,133 Cube Fiber, 9,519 Hypercube, 330 unit alloy, 870 weapon alloy, 240 armor alloy, 180 engine alloy; Fleet 1 +13.6%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
117. Hunter Lepus QA 14 → Elderberry QA 12 (convert): Fleet 1 +0.00% (30 armor alloy, 28 Fluid back, 73 Hyperfluid back). Running total 103,310 Fluid, 21,681 Hyperfluid, 38,133 Cube Fiber, 9,519 Hypercube, 330 unit alloy, 870 weapon alloy, 270 armor alloy, 180 engine alloy; Fleet 1 +13.6%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
118. Pyxis White Elm QA 24 → 25 (score 125): Fleet 1 +0.01% (361 Fluid, 84 Hyperfluid). Running total 103,671 Fluid, 21,765 Hyperfluid, 38,133 Cube Fiber, 9,519 Hypercube, 330 unit alloy, 870 weapon alloy, 270 armor alloy, 180 engine alloy; Fleet 1 +13.6%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
119. Crescent Styx AKS 11 → Cycad AKS 9 (convert): Fleet 1 +0.00% (90 unit alloy, 348 Fluid back, 75 Hyperfluid back). Running total 103,323 Fluid, 21,690 Hyperfluid, 38,133 Cube Fiber, 9,519 Hypercube, 420 unit alloy, 870 weapon alloy, 270 armor alloy, 180 engine alloy; Fleet 1 +13.6%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
120. Crescent Cycad AKS 9 → 11 (score 125): Fleet 1 +0.00% (1,029 Fluid, 75 Hyperfluid). Running total 104,352 Fluid, 21,765 Hyperfluid, 38,133 Cube Fiber, 9,519 Hypercube, 420 unit alloy, 870 weapon alloy, 270 armor alloy, 180 engine alloy; Fleet 1 +13.6%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
121. Kthaw'keth Lv70 70 → 71: Fleet 1 +0.00% (1,160 Cube Fiber, 148 Hypercube). Running total 104,352 Fluid, 21,765 Hyperfluid, 39,293 Cube Fiber, 9,667 Hypercube, 420 unit alloy, 870 weapon alloy, 270 armor alloy, 180 engine alloy; Fleet 1 +13.6%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
122. Mechanical Pavo SG 10 → Blue Oak SG 8 (convert): Fleet 1 +0.00% (30 unit alloy, 120 Fluid back). Running total 104,232 Fluid, 21,765 Hyperfluid, 39,293 Cube Fiber, 9,667 Hypercube, 450 unit alloy, 870 weapon alloy, 270 armor alloy, 180 engine alloy; Fleet 1 +13.6%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
123. Mechanical Blue Oak SG 8 → 10 (score 125): Fleet 1 +0.00% (278 Fluid). Running total 104,510 Fluid, 21,765 Hyperfluid, 39,293 Cube Fiber, 9,667 Hypercube, 450 unit alloy, 870 weapon alloy, 270 armor alloy, 180 engine alloy; Fleet 1 +13.6%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
124. Mechanical Auriga QA 15 → Chirico QA 12 (convert): Fleet 1 +0.00% (90 armor alloy, 613 Fluid back, 416 Hyperfluid back). Running total 103,897 Fluid, 21,349 Hyperfluid, 39,293 Cube Fiber, 9,667 Hypercube, 450 unit alloy, 870 weapon alloy, 360 armor alloy, 180 engine alloy; Fleet 1 +13.6%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
125. Pyxis Pollock GRG 25 → 26 (score 125): Fleet 1 +0.07% (1,240 Fluid, 282 Hyperfluid). Running total 105,137 Fluid, 21,631 Hyperfluid, 39,293 Cube Fiber, 9,667 Hypercube, 450 unit alloy, 870 weapon alloy, 360 armor alloy, 180 engine alloy; Fleet 1 +13.7%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
126. Kthaw'keth Lv70 Pollock GRG 12 → 13 (score 125): Fleet 1 +0.01% (627 Fluid, 135 Hyperfluid). Running total 105,764 Fluid, 21,766 Hyperfluid, 39,293 Cube Fiber, 9,667 Hypercube, 450 unit alloy, 870 weapon alloy, 360 armor alloy, 180 engine alloy; Fleet 1 +13.7%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
127. Mechanical Sculptor QA 13 → Schlemmer QA 11 (convert): Fleet 1 +0.00% (150 armor alloy, 370 Fluid back, 407 Hyperfluid back). Running total 105,394 Fluid, 21,359 Hyperfluid, 39,293 Cube Fiber, 9,667 Hypercube, 450 unit alloy, 870 weapon alloy, 510 armor alloy, 180 engine alloy; Fleet 1 +13.7%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
128. Pyxis Pollock GRG 25 → 26 (score 125): Fleet 1 +0.07% (1,240 Fluid, 282 Hyperfluid). Running total 106,634 Fluid, 21,641 Hyperfluid, 39,293 Cube Fiber, 9,667 Hypercube, 450 unit alloy, 870 weapon alloy, 510 armor alloy, 180 engine alloy; Fleet 1 +13.8%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
129. Crescent Cycad AKS 11 → 12 (score 125): Fleet 1 +0.00% (580 Fluid, 100 Hyperfluid). Running total 107,214 Fluid, 21,741 Hyperfluid, 39,293 Cube Fiber, 9,667 Hypercube, 450 unit alloy, 870 weapon alloy, 510 armor alloy, 180 engine alloy; Fleet 1 +13.8%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
130. Kthaw'keth Lv70 Vulpecula ALS 10 → Spruce ALS 8 (convert): Fleet 1 +0.00% (150 unit alloy, 804 Fluid back). Running total 106,410 Fluid, 21,741 Hyperfluid, 39,293 Cube Fiber, 9,667 Hypercube, 600 unit alloy, 870 weapon alloy, 510 armor alloy, 180 engine alloy; Fleet 1 +13.8%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
131. Kthaw'keth Lv70 Spruce ALS 8 → 10 (score 125): Fleet 1 +0.00% (1,860 Fluid). Running total 108,270 Fluid, 21,741 Hyperfluid, 39,293 Cube Fiber, 9,667 Hypercube, 600 unit alloy, 870 weapon alloy, 510 armor alloy, 180 engine alloy; Fleet 1 +13.8%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
132. Mechanical Blue Oak SG 10 → 11 (score 125): Fleet 1 +0.00% (159 Fluid, 23 Hyperfluid). Running total 108,429 Fluid, 21,764 Hyperfluid, 39,293 Cube Fiber, 9,667 Hypercube, 600 unit alloy, 870 weapon alloy, 510 armor alloy, 180 engine alloy; Fleet 1 +13.8%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
133. Undead Zeus Horologium QA 13 → Ginzburg QA 11 (convert): Fleet 1 +0.00% (90 armor alloy, 186 Fluid back, 204 Hyperfluid back). Running total 108,243 Fluid, 21,560 Hyperfluid, 39,293 Cube Fiber, 9,667 Hypercube, 600 unit alloy, 870 weapon alloy, 600 armor alloy, 180 engine alloy; Fleet 1 +13.8%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
134. Mechanical Tatlin GRG 11 → 12 (score 125): Fleet 1 +0.03% (1,160 Fluid, 200 Hyperfluid). Running total 109,403 Fluid, 21,760 Hyperfluid, 39,293 Cube Fiber, 9,667 Hypercube, 600 unit alloy, 870 weapon alloy, 600 armor alloy, 180 engine alloy; Fleet 1 +13.8%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
135. Undead Zeus Centaurus QA 10 → Chirico QA 8 (convert): Fleet 1 +0.00% (90 armor alloy, 402 Fluid back). Running total 109,001 Fluid, 21,760 Hyperfluid, 39,293 Cube Fiber, 9,667 Hypercube, 600 unit alloy, 870 weapon alloy, 690 armor alloy, 180 engine alloy; Fleet 1 +13.8%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
136. Undead Zeus Chirico QA 8 → 10 (score 125): Fleet 1 +0.00% (930 Fluid). Running total 109,931 Fluid, 21,760 Hyperfluid, 39,293 Cube Fiber, 9,667 Hypercube, 600 unit alloy, 870 weapon alloy, 690 armor alloy, 180 engine alloy; Fleet 1 +13.8%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
137. Nebula Lv75 Styx AKS 1 → 8 from spare, for Pisces AKS 12 (fit): Fleet 2 +0.41% (1,248 Fluid). Running total 111,179 Fluid, 21,760 Hyperfluid, 39,293 Cube Fiber, 9,667 Hypercube, 600 unit alloy, 870 weapon alloy, 690 armor alloy, 180 engine alloy; Fleet 1 +13.8%, Fleet 2 +0.4%, Fleet 3 +0.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
138. Yz Pisces AKS 12 from Nebula Lv75, for Pisces AKS 10 (fit): Fleet 3 +0.69% (free). Running total 111,179 Fluid, 21,760 Hyperfluid, 39,293 Cube Fiber, 9,667 Hypercube, 600 unit alloy, 870 weapon alloy, 690 armor alloy, 180 engine alloy; Fleet 1 +13.8%, Fleet 2 +0.4%, Fleet 3 +0.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
139. Nebula Lv75 Styx AKS 8 → 10 (score 100): Fleet 2 +0.08% (704 Fluid). Running total 111,883 Fluid, 21,760 Hyperfluid, 39,293 Cube Fiber, 9,667 Hypercube, 600 unit alloy, 870 weapon alloy, 690 armor alloy, 180 engine alloy; Fleet 1 +13.8%, Fleet 2 +0.5%, Fleet 3 +0.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
140. Desolate Nesoi Rhea GC 11 → Russolo GC 9 (convert): Fleet 2 +0.30% (30 weapon alloy, 105 Fluid back, 23 Hyperfluid back). Running total 111,778 Fluid, 21,737 Hyperfluid, 39,293 Cube Fiber, 9,667 Hypercube, 600 unit alloy, 900 weapon alloy, 690 armor alloy, 180 engine alloy; Fleet 1 +13.8%, Fleet 2 +0.8%, Fleet 3 +0.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
141. Desolate Nesoi Russolo GC 9 → 10 (score 125): Fleet 2 +0.05% (150 Fluid). Running total 111,928 Fluid, 21,737 Hyperfluid, 39,293 Cube Fiber, 9,667 Hypercube, 600 unit alloy, 900 weapon alloy, 690 armor alloy, 180 engine alloy; Fleet 1 +13.8%, Fleet 2 +0.8%, Fleet 3 +0.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
142. Demeter Lv65 Rouault GRG 10 → 11 (score 125): Fleet 2 +0.06% (159 Fluid, 23 Hyperfluid). Running total 112,087 Fluid, 21,760 Hyperfluid, 39,293 Cube Fiber, 9,667 Hypercube, 600 unit alloy, 900 weapon alloy, 690 armor alloy, 180 engine alloy; Fleet 1 +13.8%, Fleet 2 +0.9%, Fleet 3 +0.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
143. Demeter Lv65 Gemini GRG 12 → Pollock GRG 10 (convert): Fleet 2 +0.84% (90 weapon alloy, 264 Fluid back, 165 Hyperfluid back). Running total 111,823 Fluid, 21,595 Hyperfluid, 39,293 Cube Fiber, 9,667 Hypercube, 600 unit alloy, 990 weapon alloy, 690 armor alloy, 180 engine alloy; Fleet 1 +13.8%, Fleet 2 +1.8%, Fleet 3 +0.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
144. Desolate Nesoi Russolo GC 10 → 11 (score 125): Fleet 2 +0.05% (159 Fluid, 23 Hyperfluid). Running total 111,982 Fluid, 21,618 Hyperfluid, 39,293 Cube Fiber, 9,667 Hypercube, 600 unit alloy, 990 weapon alloy, 690 armor alloy, 180 engine alloy; Fleet 1 +13.8%, Fleet 2 +1.8%, Fleet 3 +0.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
145. Desolate Nesoi Russolo GC 10 → 11 (score 125): Fleet 2 +0.05% (159 Fluid, 23 Hyperfluid). Running total 112,141 Fluid, 21,641 Hyperfluid, 39,293 Cube Fiber, 9,667 Hypercube, 600 unit alloy, 990 weapon alloy, 690 armor alloy, 180 engine alloy; Fleet 1 +13.8%, Fleet 2 +1.9%, Fleet 3 +0.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
146. Demeter Lv65 Pollock GRG 10 → 11 (score 125): Fleet 2 +0.17% (529 Fluid, 75 Hyperfluid). Running total 112,670 Fluid, 21,716 Hyperfluid, 39,293 Cube Fiber, 9,667 Hypercube, 600 unit alloy, 990 weapon alloy, 690 armor alloy, 180 engine alloy; Fleet 1 +13.8%, Fleet 2 +2.0%, Fleet 3 +0.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
147. Demeter Lv65 Rouault GRG 11 → 12 (score 125): Fleet 2 +0.06% (174 Fluid, 30 Hyperfluid). Running total 112,844 Fluid, 21,746 Hyperfluid, 39,293 Cube Fiber, 9,667 Hypercube, 600 unit alloy, 990 weapon alloy, 690 armor alloy, 180 engine alloy; Fleet 1 +13.8%, Fleet 2 +2.1%, Fleet 3 +0.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
148. Troy Camelopardalis AM 10 → 11 (score 100): Fleet 2 +0.02% (113 Fluid, 23 Hyperfluid). Running total 112,957 Fluid, 21,769 Hyperfluid, 39,293 Cube Fiber, 9,667 Hypercube, 600 unit alloy, 990 weapon alloy, 690 armor alloy, 180 engine alloy; Fleet 1 +13.8%, Fleet 2 +2.1%, Fleet 3 +0.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
149. Agony Hecate Monoceros GRG 13 → Rouault GRG 11 (convert): Fleet 2 +0.17% (30 weapon alloy, 56 Fluid back, 61 Hyperfluid back). Running total 112,901 Fluid, 21,708 Hyperfluid, 39,293 Cube Fiber, 9,667 Hypercube, 600 unit alloy, 1,020 weapon alloy, 690 armor alloy, 180 engine alloy; Fleet 1 +13.8%, Fleet 2 +2.3%, Fleet 3 +0.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
150. Desolate Nesoi Russolo GC 11 → 12 (score 125): Fleet 2 +0.05% (174 Fluid, 30 Hyperfluid). Running total 113,075 Fluid, 21,738 Hyperfluid, 39,293 Cube Fiber, 9,667 Hypercube, 600 unit alloy, 1,020 weapon alloy, 690 armor alloy, 180 engine alloy; Fleet 1 +13.8%, Fleet 2 +2.3%, Fleet 3 +0.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
151. Desolate Nesoi Russolo GC 11 → 12 (score 125): Fleet 2 +0.05% (174 Fluid, 30 Hyperfluid). Running total 113,249 Fluid, 21,768 Hyperfluid, 39,293 Cube Fiber, 9,667 Hypercube, 600 unit alloy, 1,020 weapon alloy, 690 armor alloy, 180 engine alloy; Fleet 1 +13.8%, Fleet 2 +2.4%, Fleet 3 +0.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
152. Nebula Lv75 Centaurus QA 18 → Chirico QA 15 (convert): Fleet 2 +0.40% (90 armor alloy, 358 Fluid back, 522 Hyperfluid back). Running total 112,891 Fluid, 21,246 Hyperfluid, 39,293 Cube Fiber, 9,667 Hypercube, 600 unit alloy, 1,020 weapon alloy, 780 armor alloy, 180 engine alloy; Fleet 1 +13.8%, Fleet 2 +2.8%, Fleet 3 +0.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
153. Pyxis Pollock GRG 26 → 27 (score 125): Fleet 1 +0.09% (1,270 Fluid, 285 Hyperfluid). Running total 114,161 Fluid, 21,531 Hyperfluid, 39,293 Cube Fiber, 9,667 Hypercube, 600 unit alloy, 1,020 weapon alloy, 780 armor alloy, 180 engine alloy; Fleet 1 +13.9%, Fleet 2 +2.8%, Fleet 3 +0.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
154. Kthaw'keth Lv70 Rothko GRG 11 → 12 (score 125): Fleet 1 +0.02% (1,160 Fluid, 200 Hyperfluid). Running total 115,321 Fluid, 21,731 Hyperfluid, 39,293 Cube Fiber, 9,667 Hypercube, 600 unit alloy, 1,020 weapon alloy, 780 armor alloy, 180 engine alloy; Fleet 1 +14.0%, Fleet 2 +2.8%, Fleet 3 +0.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
155. Demeter Lv65 Russolo GC 11 → 12 (score 125): Fleet 2 +0.05% (174 Fluid, 30 Hyperfluid). Running total 115,495 Fluid, 21,761 Hyperfluid, 39,293 Cube Fiber, 9,667 Hypercube, 600 unit alloy, 1,020 weapon alloy, 780 armor alloy, 180 engine alloy; Fleet 1 +14.0%, Fleet 2 +2.8%, Fleet 3 +0.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
156. Mycenae 38 → 39: Fleet 2 +0.03% (643 Cube Fiber, 72 Hypercube). Running total 115,495 Fluid, 21,761 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 600 unit alloy, 1,020 weapon alloy, 780 armor alloy, 180 engine alloy; Fleet 1 +14.0%, Fleet 2 +2.9%, Fleet 3 +0.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
157. Agony Hecate Centaurus QA 10 → Chirico QA 8 (convert): Fleet 2 +0.27% (90 armor alloy, 402 Fluid back). Running total 115,093 Fluid, 21,761 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 600 unit alloy, 1,020 weapon alloy, 870 armor alloy, 180 engine alloy; Fleet 1 +14.0%, Fleet 2 +3.2%, Fleet 3 +0.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
158. Agony Hecate Chirico QA 8 → 10 (score 125): Fleet 2 +0.19% (930 Fluid). Running total 116,023 Fluid, 21,761 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 600 unit alloy, 1,020 weapon alloy, 870 armor alloy, 180 engine alloy; Fleet 1 +14.0%, Fleet 2 +3.4%, Fleet 3 +0.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
159. Agony Hecate Proteus QA 10 → Huelsenbeck QA 8 (convert): Fleet 2 +1.13% (150 armor alloy, 804 Fluid back). Running total 115,219 Fluid, 21,761 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 600 unit alloy, 1,020 weapon alloy, 1,020 armor alloy, 180 engine alloy; Fleet 1 +14.0%, Fleet 2 +4.5%, Fleet 3 +0.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
160. Agony Hecate Huelsenbeck QA 8 → 10 (score 125): Fleet 2 +0.52% (1,860 Fluid). Running total 117,079 Fluid, 21,761 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 600 unit alloy, 1,020 weapon alloy, 1,020 armor alloy, 180 engine alloy; Fleet 1 +14.0%, Fleet 2 +5.1%, Fleet 3 +0.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
161. Demeter Lv65 Pavo SG 10 → Blue Oak SG 8 (convert): Fleet 2 +0.10% (30 unit alloy, 120 Fluid back). Running total 116,959 Fluid, 21,761 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 630 unit alloy, 1,020 weapon alloy, 1,020 armor alloy, 180 engine alloy; Fleet 1 +14.0%, Fleet 2 +5.2%, Fleet 3 +0.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
162. Demeter Lv65 Blue Oak SG 8 → 10 (score 125): Fleet 2 +0.03% (278 Fluid). Running total 117,237 Fluid, 21,761 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 630 unit alloy, 1,020 weapon alloy, 1,020 armor alloy, 180 engine alloy; Fleet 1 +14.0%, Fleet 2 +5.2%, Fleet 3 +0.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
163. Demeter Lv65 Pavo SG 10 → Blue Oak SG 8 (convert): Fleet 2 +0.10% (30 unit alloy, 120 Fluid back). Running total 117,117 Fluid, 21,761 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 660 unit alloy, 1,020 weapon alloy, 1,020 armor alloy, 180 engine alloy; Fleet 1 +14.0%, Fleet 2 +5.3%, Fleet 3 +0.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
164. Demeter Lv65 Blue Oak SG 8 → 10 (score 125): Fleet 2 +0.03% (278 Fluid). Running total 117,395 Fluid, 21,761 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 660 unit alloy, 1,020 weapon alloy, 1,020 armor alloy, 180 engine alloy; Fleet 1 +14.0%, Fleet 2 +5.3%, Fleet 3 +0.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
165. Musca Borealis Dione CG 1 → 10 from spare, for Enceladus CG 10 (fit): Fleet 2 +0.01% (585 Fluid). Running total 117,980 Fluid, 21,761 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 660 unit alloy, 1,020 weapon alloy, 1,020 armor alloy, 180 engine alloy; Fleet 1 +14.0%, Fleet 2 +5.3%, Fleet 3 +0.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
166. Pacificator Pavo SG 10 → Blue Oak SG 8 (convert): Fleet 2 +0.06% (30 unit alloy, 120 Fluid back). Running total 117,860 Fluid, 21,761 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 690 unit alloy, 1,020 weapon alloy, 1,020 armor alloy, 180 engine alloy; Fleet 1 +14.0%, Fleet 2 +5.4%, Fleet 3 +0.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
167. Pacificator Blue Oak SG 8 → 10 (score 125): Fleet 2 +0.01% (278 Fluid). Running total 118,138 Fluid, 21,761 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 690 unit alloy, 1,020 weapon alloy, 1,020 armor alloy, 180 engine alloy; Fleet 1 +14.0%, Fleet 2 +5.4%, Fleet 3 +0.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
168. Pacificator Pavo SG 10 → Blue Oak SG 8 (convert): Fleet 2 +0.05% (30 unit alloy, 120 Fluid back). Running total 118,018 Fluid, 21,761 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 720 unit alloy, 1,020 weapon alloy, 1,020 armor alloy, 180 engine alloy; Fleet 1 +14.0%, Fleet 2 +5.5%, Fleet 3 +0.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
169. Pacificator Blue Oak SG 8 → 10 (score 125): Fleet 2 +0.01% (278 Fluid). Running total 118,296 Fluid, 21,761 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 720 unit alloy, 1,020 weapon alloy, 1,020 armor alloy, 180 engine alloy; Fleet 1 +14.0%, Fleet 2 +5.5%, Fleet 3 +0.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
170. Desolate Nesoi Lupus FC 10 → Delonix FC 8 (convert): Fleet 2 +0.13% (90 unit alloy, 402 Fluid back). Running total 117,894 Fluid, 21,761 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 810 unit alloy, 1,020 weapon alloy, 1,020 armor alloy, 180 engine alloy; Fleet 1 +14.0%, Fleet 2 +5.6%, Fleet 3 +0.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
171. Desolate Nesoi Delonix FC 8 → 10 (score 125): Fleet 2 +0.14% (930 Fluid). Running total 118,824 Fluid, 21,761 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 810 unit alloy, 1,020 weapon alloy, 1,020 armor alloy, 180 engine alloy; Fleet 1 +14.0%, Fleet 2 +5.8%, Fleet 3 +0.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
172. Desolate Nesoi Lupus FC 10 → Delonix FC 8 (convert): Fleet 2 +0.13% (90 unit alloy, 402 Fluid back). Running total 118,422 Fluid, 21,761 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 900 unit alloy, 1,020 weapon alloy, 1,020 armor alloy, 180 engine alloy; Fleet 1 +14.0%, Fleet 2 +5.9%, Fleet 3 +0.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
173. Desolate Nesoi Delonix FC 8 → 10 (score 125): Fleet 2 +0.14% (930 Fluid). Running total 119,352 Fluid, 21,761 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 900 unit alloy, 1,020 weapon alloy, 1,020 armor alloy, 180 engine alloy; Fleet 1 +14.0%, Fleet 2 +6.1%, Fleet 3 +0.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
174. Musca Borealis Coma AE 10 → Feininger PE 8 (convert): Fleet 2 +0.45% (180 engine alloy, 402 Fluid back). Running total 118,950 Fluid, 21,761 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 900 unit alloy, 1,020 weapon alloy, 1,020 armor alloy, 360 engine alloy; Fleet 1 +14.0%, Fleet 2 +6.5%, Fleet 3 +0.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
175. Musca Borealis Feininger PE 8 → 10 (score 125): Fleet 2 +0.09% (930 Fluid). Running total 119,880 Fluid, 21,761 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 900 unit alloy, 1,020 weapon alloy, 1,020 armor alloy, 360 engine alloy; Fleet 1 +14.0%, Fleet 2 +6.6%, Fleet 3 +0.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
176. Demeter Lv65 Grus AE 10 → Redbud AE 8 (convert): Fleet 2 +0.16% (60 engine alloy, 120 Fluid back). Running total 119,760 Fluid, 21,761 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 900 unit alloy, 1,020 weapon alloy, 1,020 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +6.8%, Fleet 3 +0.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
177. Demeter Lv65 Redbud AE 8 → 10 (score 125): Fleet 2 +0.01% (278 Fluid). Running total 120,038 Fluid, 21,761 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 900 unit alloy, 1,020 weapon alloy, 1,020 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +6.8%, Fleet 3 +0.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
178. Agony Hecate Styx AKS 10 → Cycad AKS 8 (convert): Fleet 2 +0.12% (90 unit alloy, 402 Fluid back). Running total 119,636 Fluid, 21,761 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 990 unit alloy, 1,020 weapon alloy, 1,020 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.0%, Fleet 3 +0.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
179. Agony Hecate Cycad AKS 8 → 10 (score 125): Fleet 2 +0.13% (930 Fluid). Running total 120,566 Fluid, 21,761 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 990 unit alloy, 1,020 weapon alloy, 1,020 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.1%, Fleet 3 +0.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
180. Desolate Nesoi Pavo SG 12 → Blue Oak SG 10 (convert): Fleet 2 +0.04% (30 unit alloy, 80 Fluid back, 50 Hyperfluid back). Running total 120,486 Fluid, 21,711 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 1,020 unit alloy, 1,020 weapon alloy, 1,020 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.1%, Fleet 3 +0.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
181. Demeter Lv65 Rouault GRG 12 → 13 (score 125): Fleet 2 +0.06% (186 Fluid, 40 Hyperfluid). Running total 120,672 Fluid, 21,751 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 1,020 unit alloy, 1,020 weapon alloy, 1,020 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.2%, Fleet 3 +0.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
182. Demeter Lv65 Lepus QA 10 → Elderberry QA 8 (convert): Fleet 2 +0.01% (30 armor alloy, 120 Fluid back). Running total 120,552 Fluid, 21,751 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 1,020 unit alloy, 1,020 weapon alloy, 1,050 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.2%, Fleet 3 +0.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
183. Demeter Lv65 Elderberry QA 8 → 10 (score 125): Fleet 2 +0.01% (278 Fluid). Running total 120,830 Fluid, 21,751 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 1,020 unit alloy, 1,020 weapon alloy, 1,050 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.2%, Fleet 3 +0.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
184. Demeter Lv65 Grus QA 10 → Elderberry QA 8 (convert): Fleet 2 +0.01% (30 armor alloy, 120 Fluid back). Running total 120,710 Fluid, 21,751 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 1,020 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.2%, Fleet 3 +0.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
185. Demeter Lv65 Elderberry QA 8 → 10 (score 125): Fleet 2 +0.01% (278 Fluid). Running total 120,988 Fluid, 21,751 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 1,020 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.2%, Fleet 3 +0.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
186. Caelum Lv45 Libra FC 1 → 2 (score 80): Fleet 3 +2.35% (90 Fluid). Running total 121,078 Fluid, 21,751 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 1,020 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.2%, Fleet 3 +3.2%, Fleet 4 +0.2%, Fleet 5 +0.5%.
187. Lura Lupus FC 1 → 2 (score 100): Fleet 3 +0.04% (90 Fluid). Running total 121,168 Fluid, 21,751 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 1,020 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.2%, Fleet 3 +3.2%, Fleet 4 +0.2%, Fleet 5 +0.5%.
188. Caelum Lv45 Libra FC 2 → 3 (score 80): Fleet 3 +0.04% (114 Fluid). Running total 121,282 Fluid, 21,751 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 1,020 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.2%, Fleet 3 +3.3%, Fleet 4 +0.2%, Fleet 5 +0.5%.
189. Lura Lupus FC 2 → 3 (score 100): Fleet 3 +0.04% (114 Fluid). Running total 121,396 Fluid, 21,751 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 1,020 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.2%, Fleet 3 +3.3%, Fleet 4 +0.2%, Fleet 5 +0.5%.
190. Lura Amalthea FC 1 → 2 (score 80): Fleet 3 +0.06% (180 Fluid). Running total 121,576 Fluid, 21,751 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 1,020 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.2%, Fleet 3 +3.4%, Fleet 4 +0.2%, Fleet 5 +0.5%.
191. Caelum Lv45 Libra FC 3 → 4 (score 80): Fleet 3 +0.04% (141 Fluid). Running total 121,717 Fluid, 21,751 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 1,020 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.2%, Fleet 3 +3.4%, Fleet 4 +0.2%, Fleet 5 +0.5%.
192. Lura Lupus FC 3 → 4 (score 100): Fleet 3 +0.04% (141 Fluid). Running total 121,858 Fluid, 21,751 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 1,020 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.2%, Fleet 3 +3.4%, Fleet 4 +0.2%, Fleet 5 +0.5%.
193. Lura Amalthea FC 2 → 3 (score 80): Fleet 3 +0.06% (227 Fluid). Running total 122,085 Fluid, 21,751 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 1,020 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.2%, Fleet 3 +3.5%, Fleet 4 +0.2%, Fleet 5 +0.5%.
194. Caelum Lv45 Libra FC 4 → 5 (score 80): Fleet 3 +0.04% (171 Fluid). Running total 122,256 Fluid, 21,751 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 1,020 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.2%, Fleet 3 +3.5%, Fleet 4 +0.2%, Fleet 5 +0.5%.
195. Lura Lupus FC 4 → 5 (score 100): Fleet 3 +0.04% (171 Fluid). Running total 122,427 Fluid, 21,751 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 1,020 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.2%, Fleet 3 +3.6%, Fleet 4 +0.2%, Fleet 5 +0.5%.
196. Lura Amalthea FC 3 → 4 (score 80): Fleet 3 +0.06% (281 Fluid). Running total 122,708 Fluid, 21,751 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 1,020 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.2%, Fleet 3 +3.6%, Fleet 4 +0.2%, Fleet 5 +0.5%.
197. Lura Lupus FC 5 → 6 (score 100): Fleet 3 +0.04% (205 Fluid). Running total 122,913 Fluid, 21,751 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 1,020 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.2%, Fleet 3 +3.7%, Fleet 4 +0.2%, Fleet 5 +0.5%.
198. Caelum Lv45 Libra FC 5 → 7 (score 80): Fleet 3 +0.08% (448 Fluid). Running total 123,361 Fluid, 21,751 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 1,020 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.2%, Fleet 3 +3.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
199. Lura Amalthea FC 4 → 5 (score 80): Fleet 3 +0.06% (342 Fluid). Running total 123,703 Fluid, 21,751 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 1,020 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.2%, Fleet 3 +3.8%, Fleet 4 +0.2%, Fleet 5 +0.5%.
200. Lura Lupus FC 6 → 7 (score 100): Fleet 3 +0.04% (243 Fluid). Running total 123,946 Fluid, 21,751 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 1,020 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.2%, Fleet 3 +3.9%, Fleet 4 +0.2%, Fleet 5 +0.5%.
201. Lura Thebe ALS 1 → 2 (score 80): Fleet 3 +0.03% (180 Fluid). Running total 124,126 Fluid, 21,751 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 1,020 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.2%, Fleet 3 +3.9%, Fleet 4 +0.2%, Fleet 5 +0.5%.
202. Lura Lupus FC 7 → 8 (score 100): Fleet 3 +0.04% (284 Fluid). Running total 124,410 Fluid, 21,751 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 1,020 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.2%, Fleet 3 +3.9%, Fleet 4 +0.2%, Fleet 5 +0.5%.
203. Lura Amalthea FC 5 → 6 (score 80): Fleet 3 +0.06% (410 Fluid). Running total 124,820 Fluid, 21,751 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 1,020 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.2%, Fleet 3 +4.0%, Fleet 4 +0.2%, Fleet 5 +0.5%.
204. Caelum Lv45 Libra FC 7 → 9 (score 80): Fleet 3 +0.08% (612 Fluid). Running total 125,432 Fluid, 21,751 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 1,020 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.2%, Fleet 3 +4.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
205. Lura Lupus FC 8 → 9 (score 100): Fleet 3 +0.04% (328 Fluid). Running total 125,760 Fluid, 21,751 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 1,020 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.2%, Fleet 3 +4.1%, Fleet 4 +0.2%, Fleet 5 +0.5%.
206. Lura Amalthea FC 6 → 8 (score 80): Fleet 3 +0.12% (1,052 Fluid). Running total 126,812 Fluid, 21,751 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 1,020 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.2%, Fleet 3 +4.3%, Fleet 4 +0.2%, Fleet 5 +0.5%.
207. Lura Lupus FC 9 → 10 (score 100): Fleet 3 +0.04% (376 Fluid). Running total 127,188 Fluid, 21,751 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 1,020 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.2%, Fleet 3 +4.3%, Fleet 4 +0.2%, Fleet 5 +0.5%.
208. Caelum Lv45 Libra FC 9 → 10 (score 80): Fleet 3 +0.04% (376 Fluid). Running total 127,564 Fluid, 21,751 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 1,020 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.2%, Fleet 3 +4.3%, Fleet 4 +0.2%, Fleet 5 +0.5%.
209. Caelum Lv45 Centaurus QA 1 → 9 from spare, for Ciza NA 10 (fit): Fleet 3 +0.16% (1,576 Fluid). Running total 129,140 Fluid, 21,751 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 1,020 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.2%, Fleet 3 +4.5%, Fleet 4 +0.2%, Fleet 5 +0.5%.
210. Puck Lv60 Ciza NA 10 from Caelum Lv45, for Oberon NA 10 (fit): Fleet 4 +3.37% (free). Running total 129,140 Fluid, 21,751 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 1,020 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.2%, Fleet 3 +4.5%, Fleet 4 +3.6%, Fleet 5 +0.5%.
211. Lura Thebe ALS 2 → 3 (score 80): Fleet 3 +0.03% (227 Fluid). Running total 129,367 Fluid, 21,751 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 1,020 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.2%, Fleet 3 +4.5%, Fleet 4 +3.6%, Fleet 5 +0.5%.
212. Caelum Lv45 Centaurus QA 9 → 10 (score 100): Fleet 3 +0.04% (376 Fluid). Running total 129,743 Fluid, 21,751 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 1,020 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.2%, Fleet 3 +4.6%, Fleet 4 +3.6%, Fleet 5 +0.5%.
213. Lura Amalthea FC 8 → 9 (score 80): Fleet 3 +0.06% (656 Fluid). Running total 130,399 Fluid, 21,751 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 1,020 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.2%, Fleet 3 +4.7%, Fleet 4 +3.6%, Fleet 5 +0.5%.
214. Lura Thebe ALS 3 → 4 (score 80): Fleet 3 +0.02% (281 Fluid). Running total 130,680 Fluid, 21,751 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 1,020 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.2%, Fleet 3 +4.7%, Fleet 4 +3.6%, Fleet 5 +0.5%.
215. Lura Amalthea FC 9 → 10 (score 80): Fleet 3 +0.06% (752 Fluid). Running total 131,432 Fluid, 21,751 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 1,020 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.2%, Fleet 3 +4.7%, Fleet 4 +3.6%, Fleet 5 +0.5%.
216. Ophion Lv43 Leo GC 1 → 10 from spare, for Cancer GC 10 (fit): Fleet 3 +0.15% (1,952 Fluid). Running total 133,384 Fluid, 21,751 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 1,020 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.2%, Fleet 3 +4.9%, Fleet 4 +3.6%, Fleet 5 +0.5%.
217. Koliada Cancer GC 10 from Ophion Lv43, for Leo GC 10 (fit): Fleet 5 +3.47% (free). Running total 133,384 Fluid, 21,751 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 1,020 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.2%, Fleet 3 +4.9%, Fleet 4 +3.6%, Fleet 5 +4.0%.
218. Ophion Lv43 Leo GC 10 from Koliada, for Cancer GC 10 (fit): Fleet 3 +0.15% (free). Running total 133,384 Fluid, 21,751 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 1,020 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.2%, Fleet 3 +5.1%, Fleet 4 +3.6%, Fleet 5 +4.0%.
219. Caelum Lv30 Cancer GC 10 from Ophion Lv43, for Leo GC 10 (fit): Fleet 4 +0.04% (free). Running total 133,384 Fluid, 21,751 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 1,020 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.2%, Fleet 3 +5.1%, Fleet 4 +3.6%, Fleet 5 +4.0%.
220. Lura Leo GC 10 from Caelum Lv30, for Cancer GC 10 (fit): Fleet 3 +0.06% (free). Running total 133,384 Fluid, 21,751 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 1,020 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.2%, Fleet 3 +5.1%, Fleet 4 +3.6%, Fleet 5 +4.0%.
221. Dygra Cancer GC 10 from Lura, for Leo GC 10 (fit): Fleet 5 +0.01% (free). Running total 133,384 Fluid, 21,751 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 1,020 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.2%, Fleet 3 +5.1%, Fleet 4 +3.6%, Fleet 5 +4.0%.
222. Lura Leo GC 10 from Dygra, for Cancer GC 10 (fit): Fleet 3 +0.06% (free). Running total 133,384 Fluid, 21,751 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 1,020 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.2%, Fleet 3 +5.2%, Fleet 4 +3.6%, Fleet 5 +4.0%.
223. Lura Thebe ALS 4 → 5 (score 80): Fleet 3 +0.02% (342 Fluid). Running total 133,726 Fluid, 21,751 Hyperfluid, 39,936 Cube Fiber, 9,739 Hypercube, 1,020 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.2%, Fleet 3 +5.2%, Fleet 4 +3.6%, Fleet 5 +4.0%.
224. Sceptrum Lv33 33 → 34: Fleet 3 +0.14% (578 Cube Fiber, 32 Hypercube). Running total 133,726 Fluid, 21,751 Hyperfluid, 40,514 Cube Fiber, 9,771 Hypercube, 1,020 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.2%, Fleet 3 +5.3%, Fleet 4 +3.6%, Fleet 5 +4.0%.
225. Lura Thebe ALS 5 → 9 (score 80): Fleet 3 +0.05% (2,118 Fluid). Running total 135,844 Fluid, 21,751 Hyperfluid, 40,514 Cube Fiber, 9,771 Hypercube, 1,020 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.2%, Fleet 3 +5.4%, Fleet 4 +3.6%, Fleet 5 +4.0%.
226. Caelum Lv45 Pavo SG 11 → Blue Oak SG 9 (convert): Fleet 3 +0.10% (30 unit alloy, 105 Fluid back, 23 Hyperfluid back). Running total 135,739 Fluid, 21,728 Hyperfluid, 40,514 Cube Fiber, 9,771 Hypercube, 1,050 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.2%, Fleet 3 +5.5%, Fleet 4 +3.6%, Fleet 5 +4.0%.
227. Desolate Nesoi Russolo GC 12 → 13 (score 125): Fleet 2 +0.08% (186 Fluid, 40 Hyperfluid). Running total 135,925 Fluid, 21,768 Hyperfluid, 40,514 Cube Fiber, 9,771 Hypercube, 1,050 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.3%, Fleet 3 +5.5%, Fleet 4 +3.6%, Fleet 5 +4.0%.
228. Kthaw'keth Lv32 32 → 33: Fleet 3 +0.59% (376 Cube Fiber, 9 Hypercube). Running total 135,925 Fluid, 21,768 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,050 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.3%, Fleet 3 +6.1%, Fleet 4 +3.6%, Fleet 5 +4.0%.
229. Caelum Lv45 Blue Oak SG 9 → 10 (score 125): Fleet 3 +0.01% (150 Fluid). Running total 136,075 Fluid, 21,768 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,050 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.3%, Fleet 3 +6.1%, Fleet 4 +3.6%, Fleet 5 +4.0%.
230. Apollo-Indus Pavo SG 10 → Blue Oak SG 8 (convert): Fleet 3 +0.15% (30 unit alloy, 120 Fluid back). Running total 135,955 Fluid, 21,768 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,080 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.3%, Fleet 3 +6.3%, Fleet 4 +3.6%, Fleet 5 +4.0%.
231. Apollo-Indus Blue Oak SG 8 → 10 (score 125): Fleet 3 +0.04% (278 Fluid). Running total 136,233 Fluid, 21,768 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,080 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.3%, Fleet 3 +6.3%, Fleet 4 +3.6%, Fleet 5 +4.0%.
232. Lura Thebe ALS 9 → 10 (score 80): Fleet 3 +0.02% (752 Fluid). Running total 136,985 Fluid, 21,768 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,080 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.3%, Fleet 3 +6.3%, Fleet 4 +3.6%, Fleet 5 +4.0%.
233. Kthaw'keth Lv32 Dythala NA 1 → 10 from spare, for Aquarius NA 10 (fit): Fleet 3 +0.01% (585 Fluid). Running total 137,570 Fluid, 21,768 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,080 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.3%, Fleet 3 +6.4%, Fleet 4 +3.6%, Fleet 5 +4.0%.
234. Antu'valu Mensa ALS 1 → 5 (score 80): Fleet 4 +0.66% (516 Fluid). Running total 138,086 Fluid, 21,768 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,080 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.3%, Fleet 3 +6.4%, Fleet 4 +4.3%, Fleet 5 +4.0%.
235. Gloon Lv44 Thebe ALS 1 → 2 (score 80): Fleet 4 +0.14% (180 Fluid). Running total 138,266 Fluid, 21,768 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,080 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.3%, Fleet 3 +6.4%, Fleet 4 +4.4%, Fleet 5 +4.0%.
236. Antu'valu Mensa ALS 5 → 6 (score 80): Fleet 4 +0.15% (205 Fluid). Running total 138,471 Fluid, 21,768 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,080 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.3%, Fleet 3 +6.4%, Fleet 4 +4.6%, Fleet 5 +4.0%.
237. Gloon Lv44 Thebe ALS 2 → 3 (score 80): Fleet 4 +0.13% (227 Fluid). Running total 138,698 Fluid, 21,768 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,080 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.3%, Fleet 3 +6.4%, Fleet 4 +4.7%, Fleet 5 +4.0%.
238. Antu'valu Mensa ALS 6 → 8 (score 80): Fleet 4 +0.26% (527 Fluid). Running total 139,225 Fluid, 21,768 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,080 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.3%, Fleet 3 +6.4%, Fleet 4 +5.0%, Fleet 5 +4.0%.
239. Gloon Lv44 Thebe ALS 3 → 4 (score 80): Fleet 4 +0.13% (281 Fluid). Running total 139,506 Fluid, 21,768 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,080 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.3%, Fleet 3 +6.4%, Fleet 4 +5.1%, Fleet 5 +4.0%.
240. Antu'valu Mensa ALS 8 → 9 (score 80): Fleet 4 +0.13% (328 Fluid). Running total 139,834 Fluid, 21,768 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,080 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.3%, Fleet 3 +6.4%, Fleet 4 +5.3%, Fleet 5 +4.0%.
241. Gloon Lv44 Thebe ALS 4 → 5 (score 80): Fleet 4 +0.12% (342 Fluid). Running total 140,176 Fluid, 21,768 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,080 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.3%, Fleet 3 +6.4%, Fleet 4 +5.4%, Fleet 5 +4.0%.
242. Antu'valu Mensa ALS 9 → 10 (score 80): Fleet 4 +0.12% (376 Fluid). Running total 140,552 Fluid, 21,768 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,080 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.3%, Fleet 3 +6.4%, Fleet 4 +5.5%, Fleet 5 +4.0%.
243. Gloon Lv44 Thebe ALS 5 → 10 (score 80): Fleet 4 +0.55% (2,870 Fluid). Running total 143,422 Fluid, 21,768 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,080 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.3%, Fleet 3 +6.4%, Fleet 4 +6.1%, Fleet 5 +4.0%.
244. Puck Lv60 Mensa ALS 1 → 5 (score 80): Fleet 4 +0.04% (516 Fluid). Running total 143,938 Fluid, 21,768 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,080 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.3%, Fleet 3 +6.4%, Fleet 4 +6.2%, Fleet 5 +4.0%.
245. Lam Lv30 #1 Cetus SG 1 → 9 from spare, for Kostroma SG 10 (fit): Fleet 4 +0.19% (3,148 Fluid). Running total 147,086 Fluid, 21,768 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,080 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.3%, Fleet 3 +6.4%, Fleet 4 +6.4%, Fleet 5 +4.0%.
246. Lam Lv30 #1 Cetus SG 9 → 10 (score 100): Fleet 4 +0.05% (752 Fluid). Running total 147,838 Fluid, 21,768 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,080 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.3%, Fleet 3 +6.4%, Fleet 4 +6.4%, Fleet 5 +4.0%.
247. Puck Lv60 Mensa ALS 5 → 6 (score 80): Fleet 4 +0.01% (205 Fluid). Running total 148,043 Fluid, 21,768 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,080 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.3%, Fleet 3 +6.4%, Fleet 4 +6.4%, Fleet 5 +4.0%.
248. Ophion Lv42 Dione CG 1 → 10 from spare, for Enceladus CG 10 (fit): Fleet 4 +0.02% (585 Fluid). Running total 148,628 Fluid, 21,768 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,080 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.3%, Fleet 3 +6.4%, Fleet 4 +6.5%, Fleet 5 +4.0%.
249. Puck Lv60 Mensa ALS 6 → 7 (score 80): Fleet 4 +0.01% (243 Fluid). Running total 148,871 Fluid, 21,768 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,080 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.3%, Fleet 3 +6.4%, Fleet 4 +6.5%, Fleet 5 +4.0%.
250. Lam Lv30 #1 Ognebog PL 1 → 10 from spare, for Perun PL 10 (fit): Fleet 4 +0.13% (3,900 Fluid). Running total 152,771 Fluid, 21,768 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,080 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.3%, Fleet 3 +6.4%, Fleet 4 +6.6%, Fleet 5 +4.0%.
251. Lura Perun PL 10 from Lam Lv30 #1, for Ognebog PL 10 (fit): Fleet 3 +0.01% (free). Running total 152,771 Fluid, 21,768 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,080 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.3%, Fleet 3 +6.4%, Fleet 4 +6.6%, Fleet 5 +4.0%.
252. Lam Lv30 #1 Ognebog PL 10 from spare, for Perun PL 10 (fit): Fleet 4 +0.13% (free). Running total 152,771 Fluid, 21,768 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,080 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.3%, Fleet 3 +6.4%, Fleet 4 +6.8%, Fleet 5 +4.0%.
253. Lura Bevo NA 10 from spare, for Atlas NA 10 (fit): Fleet 3 +0.00% (free). Running total 152,771 Fluid, 21,768 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,080 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.3%, Fleet 3 +6.4%, Fleet 4 +6.8%, Fleet 5 +4.0%.
254. Musca Borealis Atlas NA 10 from Lura, for Bevo NA 10 (fit): Fleet 2 +0.02% (free). Running total 152,771 Fluid, 21,768 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,080 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.4%, Fleet 3 +6.4%, Fleet 4 +6.8%, Fleet 5 +4.0%.
255. Lura Bevo NA 10 from spare, for Atlas NA 10 (fit): Fleet 3 +0.00% (free). Running total 152,771 Fluid, 21,768 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,080 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.4%, Fleet 3 +6.4%, Fleet 4 +6.8%, Fleet 5 +4.0%.
256. Yz Atlas NA 10 from Lura, for Bevo NA 10 (fit): Fleet 3 +0.01% (free). Running total 152,771 Fluid, 21,768 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,080 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.4%, Fleet 3 +6.4%, Fleet 4 +6.8%, Fleet 5 +4.0%.
257. Desolate Nesoi Pale Ripper GC 1 → 10 from spare, for Leo GC 10 (fit): Fleet 2 +0.00% (1,952 Fluid). Running total 154,723 Fluid, 21,768 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,080 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.4%, Fleet 3 +6.4%, Fleet 4 +6.8%, Fleet 5 +4.0%.
258. Shadow Nox Columba AM 1 → 10 from spare, for Eridanus AM 10 (fit): Fleet 3 +0.00% (1,952 Fluid). Running total 156,675 Fluid, 21,768 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,080 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.4%, Fleet 3 +6.4%, Fleet 4 +6.8%, Fleet 5 +4.0%.
259. Shadow Nox Columba AM 1 → 10 from spare, for Eridanus AM 10 (fit): Fleet 3 +0.00% (1,952 Fluid). Running total 158,627 Fluid, 21,768 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,080 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.4%, Fleet 3 +6.4%, Fleet 4 +6.8%, Fleet 5 +4.0%.
260. Puck Lv60 Mensa ALS 7 → 8 (score 80): Fleet 4 +0.01% (284 Fluid). Running total 158,911 Fluid, 21,768 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,080 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.4%, Fleet 3 +6.4%, Fleet 4 +6.8%, Fleet 5 +4.0%.
261. Lam Lv30 #1 Svarozhich PL 1 → 10 from spare, for Svetovid PL 10 (fit): Fleet 4 +0.07% (1,952 Fluid). Running total 160,863 Fluid, 21,768 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,080 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.4%, Fleet 3 +6.4%, Fleet 4 +6.8%, Fleet 5 +4.0%.
262. Lam Lv30 #2 Ognebog PL 1 → 10 from spare, for Perun PL 10 (fit): Fleet 4 +0.12% (3,900 Fluid). Running total 164,763 Fluid, 21,768 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,080 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.4%, Fleet 3 +6.4%, Fleet 4 +7.0%, Fleet 5 +4.0%.
263. Lam Lv30 #2 Svarozhich PL 1 → 10 from spare, for Svetovid PL 10 (fit): Fleet 4 +0.06% (1,952 Fluid). Running total 166,715 Fluid, 21,768 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,080 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.4%, Fleet 3 +6.4%, Fleet 4 +7.0%, Fleet 5 +4.0%.
264. Lam Lv30 #2 Svarozhich PL 1 → 10 from spare, for Svetovid PL 10 (fit): Fleet 4 +0.06% (1,952 Fluid). Running total 168,667 Fluid, 21,768 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,080 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.4%, Fleet 3 +6.4%, Fleet 4 +7.1%, Fleet 5 +4.0%.
265. Puck Lv60 Mensa ALS 8 → 10 (score 80): Fleet 4 +0.02% (704 Fluid). Running total 169,371 Fluid, 21,768 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,080 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.4%, Fleet 3 +6.4%, Fleet 4 +7.1%, Fleet 5 +4.0%.
266. Nebula Lv31 Ognebog PL 1 → 10 from spare, for Perun PL 10 (fit): Fleet 4 +0.05% (3,900 Fluid). Running total 173,271 Fluid, 21,768 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,080 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.4%, Fleet 3 +6.4%, Fleet 4 +7.2%, Fleet 5 +4.0%.
267. Antu'valu Ognebog PL 1 → 10 from spare, for Perun PL 10 (fit): Fleet 4 +0.04% (3,900 Fluid). Running total 177,171 Fluid, 21,768 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,080 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.4%, Fleet 3 +6.4%, Fleet 4 +7.2%, Fleet 5 +4.0%.
268. Nebula Lv31 Svarozhich PL 1 → 10 from spare, for Svetovid PL 10 (fit): Fleet 4 +0.01% (1,952 Fluid). Running total 179,123 Fluid, 21,768 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,080 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 420 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.4%, Fleet 3 +6.4%, Fleet 4 +7.2%, Fleet 5 +4.0%.
269. Puck Lv60 Grus AE 12 → Redbud AE 10 (convert): Fleet 4 +0.15% (60 engine alloy, 80 Fluid back, 50 Hyperfluid back). Running total 179,043 Fluid, 21,718 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,080 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 480 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.4%, Fleet 3 +6.4%, Fleet 4 +7.4%, Fleet 5 +4.0%.
270. Dzta'madr Russolo GC 11 → 12 (score 125): Fleet 1 +0.01% (174 Fluid, 30 Hyperfluid). Running total 179,217 Fluid, 21,748 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,080 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 480 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.4%, Fleet 3 +6.4%, Fleet 4 +7.4%, Fleet 5 +4.0%.
271. Antu'valu Kupala NA 6 → 10 from spare, for Matergabia NA 10 (fit): Fleet 4 +0.00% (369 Fluid). Running total 179,586 Fluid, 21,748 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,080 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 480 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.4%, Fleet 3 +6.4%, Fleet 4 +7.4%, Fleet 5 +4.0%.
272. Vida Lv30 #1 Nix QA 1 → 10 from spare, for Ognyena NA 10 (fit): Fleet 5 +0.49% (3,900 Fluid). Running total 183,486 Fluid, 21,748 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,080 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 480 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.4%, Fleet 3 +6.4%, Fleet 4 +7.4%, Fleet 5 +4.5%.
273. Vida Lv30 #1 Chernebog CG 1 → 10 from spare, for Morskoy Tsar CG 10 (fit): Fleet 5 +0.09% (3,900 Fluid). Running total 187,386 Fluid, 21,748 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,080 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 480 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.4%, Fleet 3 +6.4%, Fleet 4 +7.4%, Fleet 5 +4.6%.
274. Vida Lv30 #2 Chernebog CG 1 → 10 from spare, for Morskoy Tsar CG 10 (fit): Fleet 5 +0.09% (3,900 Fluid). Running total 191,286 Fluid, 21,748 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,080 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 480 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.4%, Fleet 3 +6.4%, Fleet 4 +7.4%, Fleet 5 +4.7%.
275. Tigris Lv30 Chernebog CG 1 → 10 from spare, for Morskoy Tsar CG 10 (fit): Fleet 5 +0.02% (3,900 Fluid). Running total 195,186 Fluid, 21,748 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,080 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 480 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.4%, Fleet 3 +6.4%, Fleet 4 +7.4%, Fleet 5 +4.8%.
276. Tigris Lv30 Chernebog CG 1 → 10 from spare, for Morskoy Tsar CG 10 (fit): Fleet 5 +0.02% (3,900 Fluid). Running total 199,086 Fluid, 21,748 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,080 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 480 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.4%, Fleet 3 +6.4%, Fleet 4 +7.4%, Fleet 5 +4.8%.
277. Puck Lv35 Grus AE 10 → Redbud AE 8 (convert): Fleet 5 +0.08% (60 engine alloy, 120 Fluid back). Running total 198,966 Fluid, 21,748 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,080 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 540 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.4%, Fleet 3 +6.4%, Fleet 4 +7.4%, Fleet 5 +4.9%.
278. Puck Lv35 Redbud AE 8 → 10 (score 125): Fleet 5 +0.01% (278 Fluid). Running total 199,244 Fluid, 21,748 Hyperfluid, 40,890 Cube Fiber, 9,780 Hypercube, 1,080 unit alloy, 1,020 weapon alloy, 1,080 armor alloy, 540 engine alloy; Fleet 1 +14.0%, Fleet 2 +7.4%, Fleet 3 +6.4%, Fleet 4 +7.4%, Fleet 5 +4.9%.

## Summary

Each component from its level now to the level the list takes it to, the steps between left out; the cost is for all its lines (given after it).

**Fleet 1 · Undead Zeus**
- Weapons
  - Pollock GRG 29 → 30 ×2: 2,756 Fluid, 588 Hyperfluid (lines 22-23)
  - Rothko GRG 27 → 30 ×2: 16,104 Fluid, 3,492 Hyperfluid (lines 24-25)
- Armor
  - Centaurus QA 10 → Chirico QA 10 (convert): 90 armor alloy, 528 Fluid (lines 135-136)
  - Horologium QA 13 → Ginzburg QA 11 (convert): 90 armor alloy, 186 Fluid back, 204 Hyperfluid back (line 133)
- Units
  - Delonix FC 25 → 26: 1,240 Fluid, 282 Hyperfluid (line 45)
  - Dorado FC 14 → 17: 3,340 Fluid, 1,152 Hyperfluid (lines 27, 41, 48)
  - Lynx FC 17 → 23: 1,298 Fluid, 396 Hyperfluid (lines 31, 33, 39, 43, 46, 49)
  - Lynx FC 19 → 23: 904 Fluid, 269 Hyperfluid (lines 40, 44, 47, 50)

**Fleet 1 · Pyxis**
- Engine
  - Feininger PE 13 → 18: 3,962 Fluid, 1,112 Hyperfluid (line 53)
- Weapons
  - Pollock GRG 13 → 25: 11,566 Fluid, 2,999 Hyperfluid (lines 28, 35, 55, 66, 71, 78, 99, 110)
  - Pollock GRG 13 → 26 ×2: 25,612 Fluid, 6,562 Hyperfluid (lines 26, 30, 34, 38, 54, 57, 65, 68, 70, 73-74, 95-96, 105, 108, 125, 128)
  - Pollock GRG 13 → 27: 14,076 Fluid, 3,566 Hyperfluid (lines 29, 36, 56, 67, 72, 84, 87, 94, 153)
  - Rouault GRG 15 → 30: 5,030 Fluid, 1,220 Hyperfluid (lines 42, 51, 58, 64, 69)
- Armor
  - Ginzburg QA 21 → 26: 5,826 Fluid, 1,380 Hyperfluid (line 59)
  - White Elm QA 19 → 25: 2,001 Fluid, 489 Hyperfluid (lines 61, 118)
  - White Elm QA 26 → 30: 1,602 Fluid, 347 Hyperfluid (line 60)
- Units
  - Ficus ALS 15 → 20: 1,360 Fluid, 378 Hyperfluid (line 62)
  - Lupus FC 11 → Delonix FC 17 (convert): 4,945 Fluid, 1,095 Hyperfluid, 90 unit alloy (lines 37, 63, 76-77, 100, 112)
- Hull
  - Hull 75 → 80: 5,648 Cube Fiber, 1,264 Hypercube (line 114)

**Fleet 1 · Argo Lv80 #1**
- Engine
  - Coma AE 20 → Feininger PE 17 (convert): 180 engine alloy, 109 Fluid back, 471 Hyperfluid back (line 98)
- Armor
  - Hydra QA 25 → Chirico QA 21 (convert): 90 armor alloy, 136 Fluid back, 569 Hyperfluid back (line 103)
- Units
  - Lupus FC 14 → Delonix FC 15 (convert): 1,951 Fluid, 264 Hyperfluid, 90 unit alloy (lines 32, 101-102, 104)

**Fleet 1 · Crescent**
- Weapons
  - Hicks AM 10 → 11: 529 Fluid, 75 Hyperfluid (line 52)
- Units
  - Styx AKS 10 → Cycad AKS 12 (convert): 1,637 Fluid, 175 Hyperfluid, 90 unit alloy (lines 79, 119-120, 129)
- Hull
  - Hull 70 → 75: 10,153 Cube Fiber, 2,485 Hypercube (line 80)

**Fleet 1 · Dzta'madr**
- Weapons
  - Canes Venatici GRG 12 → Rothko GRG 10 (convert): 150 weapon alloy, 528 Fluid back, 330 Hyperfluid back (line 111)
  - Canes Venatici GRG 12 → Rothko GRG 11 (convert): 150 weapon alloy, 532 Fluid, 180 Hyperfluid back (lines 109, 113)
  - Capricornus GRG 14 → Pollock GRG 12 (convert): 90 weapon alloy, 92 Fluid back, 245 Hyperfluid back (line 107)
  - Russolo GC 11 → 12: 174 Fluid, 30 Hyperfluid (line 270)
- Armor
  - Elderberry QA 13 → 14: 204 Fluid, 50 Hyperfluid (line 92)
- Hull
  - Hull 64 → 70: 5,479 Cube Fiber, 1,474 Hypercube (line 75)

**Fleet 1 · Kthaw'keth Lv70**
- Engine
  - Triangulum Australe AE 10 → 11: 529 Fluid, 75 Hyperfluid (line 85)
- Weapons
  - Canes Venatici GRG 12 → Rothko GRG 12 (convert): 150 weapon alloy, 1,692 Fluid, 20 Hyperfluid (lines 86, 106, 154)
  - Gemini GRG 12 → Pollock GRG 13 (convert): 90 weapon alloy, 1,472 Fluid, 145 Hyperfluid (lines 81-82, 126)
- Armor
  - Horrgus QA 17 → Schlemmer QA 14 (convert): 150 armor alloy, 922 Fluid back, 1,034 Hyperfluid back (line 93)
- Units
  - Vulpecula ALS 10 → Spruce ALS 10 (convert): 150 unit alloy, 1,056 Fluid (lines 130-131)
- Hull
  - Hull 70 → 71: 1,160 Cube Fiber, 148 Hypercube (line 121)

**Fleet 1 · Mechanical**
- Weapons
  - Capricornus GRG 10 → Pollock GRG 10 (convert): 90 weapon alloy, 528 Fluid (lines 89-90)
  - Iapetus GRG 12 → Tatlin GRG 12 (convert): 150 weapon alloy, 1,692 Fluid, 20 Hyperfluid (lines 83, 97, 134)
- Armor
  - Auriga QA 15 → Chirico QA 12 (convert): 90 armor alloy, 613 Fluid back, 416 Hyperfluid back (line 124)
  - Sculptor QA 13 → Schlemmer QA 11 (convert): 150 armor alloy, 370 Fluid back, 407 Hyperfluid back (line 127)
- Units
  - Dorado FC 10 → Cedar FC 10 (convert): 150 unit alloy, 1,056 Fluid (lines 115-116)
  - Pavo SG 10 → Blue Oak SG 11 (convert): 30 unit alloy, 317 Fluid, 23 Hyperfluid (lines 122-123, 132)
- Hull
  - Hull 60 → 76: 16,853 Cube Fiber, 4,296 Hypercube (lines 88, 91)

**Fleet 1 · Hunter**
- Armor
  - Lepus QA 14 → Elderberry QA 12 (convert): 30 armor alloy, 28 Fluid back, 73 Hyperfluid back (line 117)

**Fleet 2 · Nebula Lv75**
- Armor
  - Centaurus QA 18 → Chirico QA 15 (convert): 90 armor alloy, 358 Fluid back, 522 Hyperfluid back (line 152)
- Units
  - Styx AKS 1 → 10 (from spare, for Pisces AKS 12): 1,952 Fluid (lines 137, 139)

**Fleet 2 · Desolate Nesoi**
- Weapons
  - Pale Ripper GC 1 → 10 (from spare, for Leo GC 10): 1,952 Fluid (line 257)
  - Rhea GC 11 → Russolo GC 13 (convert): 30 weapon alloy, 564 Fluid, 70 Hyperfluid (lines 140-141, 144, 150, 227)
  - Russolo GC 10 → 12: 333 Fluid, 53 Hyperfluid (lines 145, 151)
- Units
  - Lupus FC 10 → Delonix FC 10 (convert) ×2: 180 unit alloy, 1,056 Fluid (lines 170-173)
  - Pavo SG 12 → Blue Oak SG 10 (convert): 30 unit alloy, 80 Fluid back, 50 Hyperfluid back (line 180)

**Fleet 2 · Demeter Lv65**
- Engine
  - Grus AE 10 → Redbud AE 10 (convert): 60 engine alloy, 158 Fluid (lines 176-177)
- Weapons
  - Gemini GRG 12 → Pollock GRG 11 (convert): 90 weapon alloy, 265 Fluid, 90 Hyperfluid back (lines 143, 146)
  - Rouault GRG 10 → 13: 519 Fluid, 93 Hyperfluid (lines 142, 147, 181)
  - Russolo GC 11 → 12: 174 Fluid, 30 Hyperfluid (line 155)
- Armor
  - Grus QA 10 → Elderberry QA 10 (convert): 30 armor alloy, 158 Fluid (lines 184-185)
  - Lepus QA 10 → Elderberry QA 10 (convert): 30 armor alloy, 158 Fluid (lines 182-183)
- Units
  - Pavo SG 10 → Blue Oak SG 10 (convert) ×2: 60 unit alloy, 316 Fluid (lines 161-164)

**Fleet 2 · Troy**
- Weapons
  - Camelopardalis AM 10 → 11: 113 Fluid, 23 Hyperfluid (line 148)

**Fleet 2 · Agony Hecate**
- Weapons
  - Monoceros GRG 13 → Rouault GRG 11 (convert): 30 weapon alloy, 56 Fluid back, 61 Hyperfluid back (line 149)
- Armor
  - Centaurus QA 10 → Chirico QA 10 (convert): 90 armor alloy, 528 Fluid (lines 157-158)
  - Proteus QA 10 → Huelsenbeck QA 10 (convert): 150 armor alloy, 1,056 Fluid (lines 159-160)
- Units
  - Styx AKS 10 → Cycad AKS 10 (convert): 90 unit alloy, 528 Fluid (lines 178-179)

**Fleet 2 · Mycenae**
- Hull
  - Hull 38 → 39: 643 Cube Fiber, 72 Hypercube (line 156)

**Fleet 2 · Musca Borealis**
- Engine
  - Coma AE 10 → Feininger PE 10 (convert): 180 engine alloy, 528 Fluid (lines 174-175)
- Weapons
  - Dione CG 1 → 10 (from spare, for Enceladus CG 10): 585 Fluid (line 165)
- Armor
  - Atlas NA 10 (from Lura, for Bevo NA 10): free (line 254)

**Fleet 2 · Pacificator**
- Units
  - Pavo SG 10 → Blue Oak SG 10 (convert) ×2: 60 unit alloy, 316 Fluid (lines 166-169)

**Fleet 3 · Kthaw'keth Lv32**
- Armor
  - Dythala NA 1 → 10 (from spare, for Aquarius NA 10): 585 Fluid (line 233)
- Units
  - Teak AMS 10 (from spare, for Callisto AMS 11): free (line 2)
- Hull
  - Hull 32 → 33: 376 Cube Fiber, 9 Hypercube (line 228)

**Fleet 3 · Ophion Lv43**
- Weapons
  - Dione CG 10 (from Puck Lv35, for Enceladus CG 10): free (line 13)
  - Leo GC 1 → 10 (from spare, for Cancer GC 10): 1,952 Fluid (line 216)
  - Leo GC 10 (from Koliada, for Cancer GC 10): free (line 218)

**Fleet 3 · Yz**
- Armor
  - Atlas NA 10 (from Lura, for Bevo NA 10): free (line 256)
- Units
  - Pisces AKS 12 (from Nebula Lv75, for Pisces AKS 10): free (line 138)

**Fleet 3 · Caelum Lv45**
- Armor
  - Centaurus QA 1 → 10 (from spare, for Ciza NA 10): 1,952 Fluid (lines 209, 212)
- Units
  - Libra FC 1 → 10: 1,952 Fluid (lines 186, 188, 191, 194, 198, 204, 208)
  - Pavo SG 11 → Blue Oak SG 10 (convert): 30 unit alloy, 45 Fluid, 23 Hyperfluid back (lines 226, 229)

**Fleet 3 · Lura**
- Weapons
  - Leo GC 10 (from Caelum Lv30, for Cancer GC 10): free (line 220)
  - Leo GC 10 (from Dygra, for Cancer GC 10): free (line 222)
  - Perun PL 10 (from Lam Lv30 #1, for Ognebog PL 10): free (line 251)
- Armor
  - Bevo NA 10 (from spare, for Atlas NA 10) ×2: free (lines 253, 255)
- Units
  - Amalthea FC 1 → 10: 3,900 Fluid (lines 190, 193, 196, 199, 203, 206, 213, 215)
  - Lupus FC 1 → 10: 1,952 Fluid (lines 187, 189, 192, 195, 197, 200, 202, 205, 207)
  - Thebe ALS 1 → 10: 3,900 Fluid (lines 201, 211, 214, 223, 225, 232)

**Fleet 3 · Sceptrum Lv33**
- Hull
  - Hull 33 → 34: 578 Cube Fiber, 32 Hypercube (line 224)

**Fleet 3 · Apollo-Indus**
- Units
  - Pavo SG 10 → Blue Oak SG 10 (convert): 30 unit alloy, 158 Fluid (lines 230-231)

**Fleet 3 · Shadow Nox**
- Weapons
  - Columba AM 1 → 10 (from spare, for Eridanus AM 10) ×2: 3,904 Fluid (lines 258-259)

**Fleet 4 · Nebula Lv31**
- Weapons
  - Ognebog PL 1 → 10 (from spare, for Perun PL 10): 3,900 Fluid (line 266)
  - Svarozhich PL 1 → 10 (from spare, for Svetovid PL 10): 1,952 Fluid (line 268)
- Units
  - Callisto AMS 11 (from spare, for Callisto AMS 10): free (line 3)

**Fleet 4 · Gloon Lv44**
- Weapons
  - Umbriel AM 10 (from spare, for Miranda AM 10): free (line 4)
- Armor
  - Matergabia NA 10 (from spare, for Kupala NA 10): free (line 17)
- Units
  - Thebe ALS 1 → 10: 3,900 Fluid (lines 235, 237, 239, 241, 243)

**Fleet 4 · Antu'valu**
- Weapons
  - Ognebog PL 1 → 10 (from spare, for Perun PL 10): 3,900 Fluid (line 267)
- Armor
  - Kupala NA 6 → 10 (from spare, for Matergabia NA 10): 369 Fluid (line 271)
  - Triton NA 10 (from spare, for Lelia NA 10): free (line 6)
- Units
  - Mensa ALS 1 → 10: 1,952 Fluid (lines 234, 236, 238, 240, 242)

**Fleet 4 · Athena**
- Weapons
  - Dione CG 10 (from Puck Lv35, for Enceladus CG 10): free (line 11)

**Fleet 4 · Lam Lv30 #2**
- Weapons
  - Ognebog PL 1 → 10 (from spare, for Perun PL 10): 3,900 Fluid (line 262)
  - Svarozhich PL 1 → 10 (from spare, for Svetovid PL 10) ×2: 3,904 Fluid (lines 263-264)
- Armor
  - Triton NA 10 (from spare, for Lelia NA 10): free (line 16)

**Fleet 4 · Puck Lv60**
- Engine
  - Grus AE 12 → Redbud AE 10 (convert): 60 engine alloy, 80 Fluid back, 50 Hyperfluid back (line 269)
- Armor
  - Ciza NA 10 (from Caelum Lv45, for Oberon NA 10): free (line 210)
- Units
  - Mensa ALS 1 → 10: 1,952 Fluid (lines 244, 247, 249, 260, 265)

**Fleet 4 · Caelum Lv30**
- Weapons
  - Cancer GC 10 (from Ophion Lv43, for Leo GC 10): free (line 219)

**Fleet 4 · Lam Lv30 #1**
- Weapons
  - Ognebog PL 1 → 10 (from spare, for Perun PL 10): 3,900 Fluid (line 250)
  - Ognebog PL 10 (from spare, for Perun PL 10): free (line 252)
  - Svarozhich PL 1 → 10 (from spare, for Svetovid PL 10): 1,952 Fluid (line 261)
- Units
  - Cetus SG 1 → 10 (from spare, for Kostroma SG 10): 3,900 Fluid (lines 245-246)

**Fleet 4 · Ophion Lv42**
- Weapons
  - Dione CG 1 → 10 (from spare, for Enceladus CG 10): 585 Fluid (line 248)

**Fleet 5 · Dogoda Lv31**
- Armor
  - Ciza NA 10 (from spare, for Oberon NA 10): free (line 1)

**Fleet 5 · Nebula Lv30**
- Armor
  - Bevo NA 10 (from spare, for Atlas NA 10): free (line 19)
- Units
  - Callisto AMS 11 (from Kthaw'keth Lv32, for Callisto AMS 10): free (line 5)

**Fleet 5 · Tigris Lv30**
- Weapons
  - Chernebog CG 1 → 10 (from spare, for Morskoy Tsar CG 10) ×2: 7,800 Fluid (lines 275-276)
- Armor
  - Atlas NA 10 (from Nebula Lv30, for Bevo NA 10): free (line 20)
  - Atlas NA 10 (from Vida Lv30 #2, for Bevo NA 10): free (line 15)
  - Kupala NA 10 (from Gloon Lv44, for Matergabia NA 10): free (line 21)
  - Kupala NA 10 (from spare, for Matergabia NA 10): free (line 18)
  - Lelia NA 10 (from Antu'valu, for Triton NA 10): free (line 7)

**Fleet 5 · Puck Lv35**
- Engine
  - Grus AE 10 → Redbud AE 10 (convert): 60 engine alloy, 158 Fluid (lines 277-278)
- Weapons
  - Enceladus CG 10 (from Athena, for Dione CG 10): free (line 12)
  - Enceladus CG 10 (from spare, for Dione CG 10): free (line 8)

**Fleet 5 · Vida Lv30 #2**
- Weapons
  - Chernebog CG 1 → 10 (from spare, for Morskoy Tsar CG 10): 3,900 Fluid (line 274)
- Armor
  - Bevo NA 10 (from spare, for Atlas NA 10): free (line 14)

**Fleet 5 · Koliada**
- Weapons
  - Cancer GC 10 (from Ophion Lv43, for Leo GC 10): free (line 217)

**Fleet 5 · Dygra**
- Weapons
  - Cancer GC 10 (from Lura, for Leo GC 10): free (line 221)

**Fleet 5 · Vida Lv30 #1**
- Weapons
  - Chernebog CG 1 → 10 (from spare, for Morskoy Tsar CG 10): 3,900 Fluid (line 273)
- Armor
  - Nix QA 1 → 10 (from spare, for Ognyena NA 10): 3,900 Fluid (line 272)
