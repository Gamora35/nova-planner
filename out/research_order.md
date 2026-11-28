# Research order

Made 2026-11-13 09:53 for the fleets of data/. Each research level is valued by what it adds to the fleets in the fight simulation, weighted as settings.json fleet_weights (F1 1, F2 0.13, F3 0.023, F4 0.014, F5 0.0006); after each level the others are valued again. Research costs, times, lab limits and unlock rules are not in the data: the order is by gain per level. A level you can't do yet (lab level, another research first) doesn't change much for the lines after it: take the next one. `"lab_limit"` and `"requires"` in research.json hold one back for good (README).

## Next level of each research

What one more level gives now, best first.

| Research                      | Level   | Next level             |     F1 |     F2 |     F3 |     F4 |     F5 | Weighted |
| ----------------------------- | ------- | ---------------------- | -----: | -----: | -----: | -----: | -----: | -------: |
| High Energy Disruptor         | 6 → 7   | evasion +40            | +0.67% | +0.60% | +0.67% | +0.66% | +0.60% |   +0.66% |
| Complex Hull                  | 17 → 18 | HP +1.5%               | +0.50% | +0.51% | +0.60% | +0.47% | +0.48% |   +0.50% |
| Advanced Fire Control System  | 6 → 7   | accuracy +40           | +0.37% | +0.45% | +0.76% | +0.80% | +0.71% |   +0.39% |
| Nano Plate                    | 13 → 14 | armor +1.2%            | +0.39% | +0.25% | +0.26% | +0.14% | +0.15% |   +0.37% |
| Anti-laser Shield             | 8 → 9   | laser resistance +2%   | +0.35% | +0.28% | +0.15% | +0.12% | +0.04% |   +0.33% |
| Anti-missile System           | 8 → 9   | missile resistance +2% | +0.28% | +0.24% | +0.20% | +0.13% | +0.05% |   +0.28% |
| Hyper Energy Theory           | 5 → 6   | laser attack +1.5%     | +0.28% | +0.11% | +0.17% | +0.18% | +0.09% |   +0.26% |
| Battleship Hull Improvement   | 5 → 6   | resistance +8.5        | +0.21% | +0.26% | +0.40% | +0.41% | +0.19% |   +0.22% |
| Anti-impact Material          | 8 → 9   | kinetic resistance +2% | +0.20% | +0.37% | +0.10% | +0.06% | +0.04% |   +0.21% |
| Advanced Engagement Algorithm | 17 → 18 | attack +1%             | +0.19% | +0.22% | +0.39% | +0.38% | +0.41% |   +0.20% |
| Cruiser Hull Improvement      | 5 → 6   | resistance +7          | +0.16% | +0.34% | +0.09% | +0.23% | +0.36% |   +0.18% |
| Force Field Generate          | 17 → 18 | shield +3%             | +0.12% | +0.32% | +0.22% | +0.53% | +0.48% |   +0.15% |
| Destroyer Hull Improvement    | 13 → 14 | resistance +6          | +0.13% | +0.06% | +0.22% | +0.14% | +0.07% |   +0.13% |
| Dimensional Ballistics        | 3 → 4   | kinetic attack +1.5%   | +0.00% | +0.20% | +0.33% | +0.21% | +0.28% |   +0.03% |
| Frigate Hull Improvement      | 16 → 17 | resistance +5          | +0.00% | +0.04% | +0.09% | +0.03% | +0.12% |   +0.01% |
| Uncontrollable Fusion Theory  | 5 → 6   | missile attack +1.5%   | +0.00% | +0.02% | +0.09% | +0.20% | +0.25% |   +0.01% |

## Order

Levels of one research in a row are one line; the fleet columns are what those levels add, the last column the weighted gain of everything up to there.

|   # | Research                      | Levels  | Gives                          |      F1 |      F2 |      F3 |      F4 |      F5 | Total so far |
| --: | ----------------------------- | ------- | ------------------------------ | ------: | ------: | ------: | ------: | ------: | -----------: |
|   1 | High Energy Disruptor         | 6 → 50  | evasion +240 → +2000           | +35.01% | +35.15% | +37.80% | +37.16% | +34.43% |      +35.11% |
|   2 | Complex Hull                  | 17 → 40 | HP +23% → +57.5%               | +13.36% | +15.43% | +17.83% | +14.52% | +14.92% |      +48.80% |
|   3 | Advanced Fire Control System  | 6 → 7   | accuracy +240 → +280           |  +0.56% |  +0.67% |  +1.18% |  +1.21% |  +1.06% |      +49.39% |
|   4 | Complex Hull                  | 40 → 50 | HP +57.5% → +72.5%             |  +5.80% |  +6.52% |  +5.99% |  +6.25% |  +6.53% |      +55.28% |
|   5 | Nano Plate                    | 13 → 19 | armor +15.6% → +22.8%          |  +3.75% |  +2.39% |  +1.96% |  +1.51% |  +1.52% |      +58.81% |
|   6 | Advanced Fire Control System  | 7 → 19  | accuracy +280 → +760           |  +6.47% |  +8.82% | +15.72% | +15.88% | +14.03% |      +65.84% |
|   7 | Nano Plate                    | 19 → 21 | armor +22.8% → +25.2%          |  +1.22% |  +0.84% |  +0.71% |  +0.55% |  +0.55% |      +67.00% |
|   8 | Advanced Fire Control System  | 19 → 20 | accuracy +760 → +800           |  +0.52% |  +0.76% |  +1.42% |  +1.36% |  +1.25% |      +67.57% |
|   9 | Nano Plate                    | 21 → 26 | armor +25.2% → +31.2%          |  +3.00% |  +2.10% |  +1.80% |  +1.39% |  +1.39% |      +70.43% |
|  10 | Advanced Fire Control System  | 20 → 22 | accuracy +800 → +880           |  +1.03% |  +1.55% |  +2.90% |  +2.75% |  +2.58% |      +71.57% |
|  11 | Nano Plate                    | 26 → 27 | armor +31.2% → +32.4%          |  +0.60% |  +0.42% |  +0.37% |  +0.28% |  +0.28% |      +72.15% |
|  12 | Advanced Fire Control System  | 22 → 26 | accuracy +880 → +1040          |  +2.06% |  +3.18% |  +5.91% |  +5.58% |  +5.39% |      +74.45% |
|  13 | Nano Plate                    | 27 → 28 | armor +32.4% → +33.6%          |  +0.61% |  +0.43% |  +0.38% |  +0.29% |  +0.29% |      +75.03% |
|  14 | Anti-laser Shield             | 8 → 9   | laser resistance +16% → +18%   |  +0.60% |  +0.54% |  +0.31% |  +0.26% |  +0.08% |      +75.61% |
|  15 | Advanced Fire Control System  | 26 → 27 | accuracy +1040 → +1080         |  +0.52% |  +0.82% |  +1.49% |  +1.41% |  +1.42% |      +76.19% |
|  16 | Nano Plate                    | 28 → 29 | armor +33.6% → +34.8%          |  +0.61% |  +0.43% |  +0.38% |  +0.29% |  +0.29% |      +76.78% |
|  17 | Advanced Fire Control System  | 27 → 30 | accuracy +1080 → +1200         |  +1.56% |  +2.49% |  +4.52% |  +4.27% |  +4.38% |      +78.53% |
|  18 | Nano Plate                    | 29 → 30 | armor +34.8% → +36%            |  +0.62% |  +0.44% |  +0.39% |  +0.30% |  +0.30% |      +79.12% |
|  19 | Advanced Fire Control System  | 30 → 33 | accuracy +1200 → +1320         |  +1.57% |  +2.56% |  +4.57% |  +4.33% |  +4.49% |      +80.89% |
|  20 | Anti-laser Shield             | 9 → 10  | laser resistance +18% → +20%   |  +0.61% |  +0.56% |  +0.32% |  +0.27% |  +0.08% |      +81.48% |
|  21 | Advanced Fire Control System  | 33 → 36 | accuracy +1320 → +1440         |  +1.57% |  +2.62% |  +4.62% |  +4.40% |  +4.57% |      +83.27% |
|  22 | Nano Plate                    | 30 → 31 | armor +36% → +37.2%            |  +0.62% |  +0.46% |  +0.41% |  +0.29% |  +0.31% |      +83.86% |
|  23 | Advanced Fire Control System  | 36 → 38 | accuracy +1440 → +1520         |  +1.05% |  +1.77% |  +3.11% |  +2.97% |  +3.09% |      +85.06% |
|  24 | Anti-laser Shield             | 10 → 13 | laser resistance +20% → +26%   |  +1.82% |  +1.70% |  +0.99% |  +0.83% |  +0.24% |      +86.84% |
|  25 | Nano Plate                    | 31 → 32 | armor +37.2% → +38.4%          |  +0.61% |  +0.46% |  +0.42% |  +0.30% |  +0.32% |      +87.42% |
|  26 | Anti-laser Shield             | 13 → 14 | laser resistance +26% → +28%   |  +0.60% |  +0.56% |  +0.33% |  +0.28% |  +0.08% |      +88.01% |
|  27 | Nano Plate                    | 32 → 36 | armor +38.4% → +43.2%          |  +2.43% |  +1.86% |  +1.67% |  +1.20% |  +1.26% |      +90.34% |
|  28 | Anti-laser Shield             | 14 → 15 | laser resistance +28% → +30%   |  +0.60% |  +0.56% |  +0.33% |  +0.28% |  +0.08% |      +90.93% |
|  29 | Nano Plate                    | 36 → 40 | armor +43.2% → +48%            |  +2.44% |  +1.87% |  +1.67% |  +1.20% |  +1.26% |      +93.27% |
|  30 | Anti-laser Shield             | 15 → 16 | laser resistance +30% → +32%   |  +0.60% |  +0.56% |  +0.33% |  +0.28% |  +0.08% |      +93.86% |
|  31 | Nano Plate                    | 40 → 41 | armor +48% → +49.2%            |  +0.61% |  +0.47% |  +0.42% |  +0.30% |  +0.32% |      +94.45% |
|  32 | Anti-laser Shield             | 16 → 17 | laser resistance +32% → +34%   |  +0.59% |  +0.56% |  +0.33% |  +0.28% |  +0.08% |      +95.03% |
|  33 | Nano Plate                    | 41 → 42 | armor +49.2% → +50.4%          |  +0.60% |  +0.47% |  +0.42% |  +0.30% |  +0.32% |      +95.61% |
|  34 | Anti-laser Shield             | 17 → 18 | laser resistance +34% → +36%   |  +0.59% |  +0.55% |  +0.33% |  +0.28% |  +0.08% |      +96.18% |
|  35 | Nano Plate                    | 42 → 46 | armor +50.4% → +55.2%          |  +2.39% |  +1.87% |  +1.68% |  +1.20% |  +1.27% |      +98.48% |
|  36 | Anti-laser Shield             | 18 → 19 | laser resistance +36% → +38%   |  +0.59% |  +0.55% |  +0.33% |  +0.28% |  +0.08% |      +99.06% |
|  37 | Nano Plate                    | 46 → 50 | armor +55.2% → +60%            |  +2.39% |  +1.87% |  +1.68% |  +1.20% |  +1.27% |     +101.37% |
|  38 | Anti-laser Shield             | 19 → 25 | laser resistance +38% → +50%   |  +3.46% |  +3.25% |  +1.94% |  +1.67% |  +0.50% |     +104.75% |
|  39 | Advanced Fire Control System  | 38 → 39 | accuracy +1520 → +1560         |  +0.45% |  +0.97% |  +1.66% |  +1.56% |  +1.62% |     +105.30% |
|  40 | Hyper Energy Theory           | 5 → 15  | laser attack +7.5% → +22.5%    |  +5.90% |  +2.63% |  +3.85% |  +3.74% |  +2.01% |     +110.76% |
|  41 | Advanced Fire Control System  | 39 → 40 | accuracy +1560 → +1600         |  +0.45% |  +0.99% |  +1.71% |  +1.60% |  +1.64% |     +111.31% |
|  42 | Hyper Energy Theory           | 15 → 16 | laser attack +22.5% → +24%     |  +0.59% |  +0.27% |  +0.39% |  +0.38% |  +0.20% |     +111.86% |
|  43 | Advanced Fire Control System  | 40 → 42 | accuracy +1600 → +1680         |  +0.90% |  +2.00% |  +3.48% |  +3.22% |  +3.31% |     +112.96% |
|  44 | Hyper Energy Theory           | 16 → 17 | laser attack +24% → +25.5%     |  +0.59% |  +0.27% |  +0.39% |  +0.38% |  +0.20% |     +113.51% |
|  45 | Advanced Fire Control System  | 42 → 47 | accuracy +1680 → +1880         |  +2.26% |  +5.15% |  +8.85% |  +8.18% |  +8.68% |     +116.29% |
|  46 | Hyper Energy Theory           | 17 → 18 | laser attack +25.5% → +27%     |  +0.60% |  +0.28% |  +0.40% |  +0.39% |  +0.21% |     +116.85% |
|  47 | Advanced Fire Control System  | 47 → 48 | accuracy +1880 → +1920         |  +0.45% |  +1.06% |  +1.79% |  +1.66% |  +1.81% |     +117.42% |
|  48 | Hyper Energy Theory           | 18 → 20 | laser attack +27% → +30%       |  +1.21% |  +0.56% |  +0.81% |  +0.79% |  +0.43% |     +118.54% |
|  49 | Anti-missile System           | 8 → 9   | missile resistance +16% → +18% |  +0.57% |  +0.55% |  +0.40% |  +0.31% |  +0.10% |     +119.10% |
|  50 | Hyper Energy Theory           | 20 → 24 | laser attack +30% → +36%       |  +2.43% |  +1.11% |  +1.62% |  +1.58% |  +0.85% |     +121.36% |
|  51 | Advanced Fire Control System  | 48 → 49 | accuracy +1920 → +1960         |  +0.45% |  +1.10% |  +1.81% |  +1.71% |  +1.83% |     +121.92% |
|  52 | Hyper Energy Theory           | 24 → 25 | laser attack +36% → +37.5%     |  +0.61% |  +0.28% |  +0.41% |  +0.40% |  +0.21% |     +122.49% |
|  53 | Advanced Fire Control System  | 49 → 50 | accuracy +1960 → +2000         |  +0.45% |  +1.13% |  +1.82% |  +1.73% |  +1.86% |     +123.05% |
|  54 | Hyper Energy Theory           | 25 → 27 | laser attack +37.5% → +40.5%   |  +1.22% |  +0.56% |  +0.82% |  +0.80% |  +0.43% |     +124.19% |
|  55 | Destroyer Hull Improvement    | 13 → 14 | resistance +78 → +84           |  +0.63% |  +0.09% |  +0.52% |  +0.42% |  +0.18% |     +124.75% |
|  56 | Anti-missile System           | 9 → 12  | missile resistance +18% → +24% |  +1.79% |  +1.65% |  +1.22% |  +0.92% |  +0.30% |     +126.51% |
|  57 | Hyper Energy Theory           | 27 → 28 | laser attack +40.5% → +42%     |  +0.62% |  +0.28% |  +0.41% |  +0.40% |  +0.22% |     +127.08% |
|  58 | Anti-missile System           | 12 → 13 | missile resistance +24% → +26% |  +0.59% |  +0.54% |  +0.40% |  +0.30% |  +0.10% |     +127.65% |
|  59 | Hyper Energy Theory           | 28 → 43 | laser attack +42% → +64.5%     |  +9.27% |  +4.27% |  +6.21% |  +6.04% |  +3.25% |     +136.26% |
|  60 | Anti-missile System           | 13 → 14 | missile resistance +26% → +28% |  +0.59% |  +0.54% |  +0.41% |  +0.31% |  +0.10% |     +136.84% |
|  61 | Destroyer Hull Improvement    | 14 → 15 | resistance +84 → +90           |  +0.65% |  +0.09% |  +0.53% |  +0.44% |  +0.19% |     +137.42% |
|  62 | Anti-missile System           | 14 → 15 | missile resistance +28% → +30% |  +0.60% |  +0.54% |  +0.40% |  +0.30% |  +0.10% |     +138.00% |
|  63 | Hyper Energy Theory           | 43 → 45 | laser attack +64.5% → +67.5%   |  +1.24% |  +0.57% |  +0.83% |  +0.81% |  +0.43% |     +139.15% |
|  64 | Anti-missile System           | 15 → 16 | missile resistance +30% → +32% |  +0.59% |  +0.53% |  +0.40% |  +0.30% |  +0.10% |     +139.73% |
|  65 | Hyper Energy Theory           | 45 → 50 | laser attack +67.5% → +75%     |  +3.12% |  +1.43% |  +2.08% |  +2.03% |  +1.09% |     +142.63% |
|  66 | Anti-missile System           | 16 → 19 | missile resistance +32% → +38% |  +1.76% |  +1.58% |  +1.19% |  +0.90% |  +0.29% |     +144.35% |
|  67 | Destroyer Hull Improvement    | 15 → 16 | resistance +90 → +96           |  +0.61% |  +0.09% |  +0.54% |  +0.44% |  +0.19% |     +144.90% |
|  68 | Cruiser Hull Improvement      | 5 → 6   | resistance +35 → +42           |  +0.59% |  +0.72% |  +0.23% |  +0.55% |  +0.87% |     +145.49% |
|  69 | Anti-missile System           | 19 → 20 | missile resistance +38% → +40% |  +0.57% |  +0.52% |  +0.39% |  +0.29% |  +0.10% |     +146.05% |
|  70 | Destroyer Hull Improvement    | 16 → 17 | resistance +96 → +102          |  +0.62% |  +0.09% |  +0.54% |  +0.44% |  +0.19% |     +146.60% |
|  71 | Cruiser Hull Improvement      | 6 → 7   | resistance +42 → +49           |  +0.56% |  +0.72% |  +0.23% |  +0.55% |  +0.87% |     +147.17% |
|  72 | Anti-missile System           | 20 → 21 | missile resistance +40% → +42% |  +0.56% |  +0.51% |  +0.38% |  +0.29% |  +0.10% |     +147.72% |
|  73 | Destroyer Hull Improvement    | 17 → 18 | resistance +102 → +108         |  +0.61% |  +0.09% |  +0.54% |  +0.44% |  +0.19% |     +148.27% |
|  74 | Anti-missile System           | 21 → 25 | missile resistance +42% → +50% |  +2.24% |  +1.99% |  +1.51% |  +1.14% |  +0.38% |     +150.45% |
|  75 | Destroyer Hull Improvement    | 18 → 19 | resistance +108 → +114         |  +0.55% |  +0.09% |  +0.54% |  +0.44% |  +0.19% |     +150.94% |
|  76 | Cruiser Hull Improvement      | 7 → 8   | resistance +49 → +56           |  +0.60% |  +0.72% |  +0.23% |  +0.55% |  +0.87% |     +151.55% |
|  77 | Destroyer Hull Improvement    | 19 → 20 | resistance +114 → +120         |  +0.56% |  +0.09% |  +0.54% |  +0.44% |  +0.19% |     +152.06% |
|  78 | Cruiser Hull Improvement      | 8 → 9   | resistance +56 → +63           |  +0.58% |  +0.72% |  +0.23% |  +0.55% |  +0.87% |     +152.64% |
|  79 | Destroyer Hull Improvement    | 20 → 21 | resistance +120 → +126         |  +0.58% |  +0.09% |  +0.54% |  +0.44% |  +0.19% |     +153.16% |
|  80 | Cruiser Hull Improvement      | 9 → 10  | resistance +63 → +70           |  +0.56% |  +0.71% |  +0.23% |  +0.55% |  +0.87% |     +153.73% |
|  81 | Destroyer Hull Improvement    | 21 → 22 | resistance +126 → +132         |  +0.59% |  +0.09% |  +0.54% |  +0.44% |  +0.19% |     +154.26% |
|  82 | Cruiser Hull Improvement      | 10 → 11 | resistance +70 → +77           |  +0.55% |  +0.71% |  +0.23% |  +0.55% |  +0.87% |     +154.82% |
|  83 | Destroyer Hull Improvement    | 22 → 23 | resistance +132 → +138         |  +0.59% |  +0.09% |  +0.54% |  +0.44% |  +0.19% |     +155.35% |
|  84 | Cruiser Hull Improvement      | 11 → 12 | resistance +77 → +84           |  +0.55% |  +0.71% |  +0.23% |  +0.48% |  +0.87% |     +155.90% |
|  85 | Destroyer Hull Improvement    | 23 → 24 | resistance +138 → +144         |  +0.59% |  +0.08% |  +0.54% |  +0.44% |  +0.19% |     +156.43% |
|  86 | Cruiser Hull Improvement      | 12 → 13 | resistance +84 → +91           |  +0.55% |  +0.66% |  +0.23% |  +0.47% |  +0.87% |     +156.98% |
|  87 | Destroyer Hull Improvement    | 24 → 25 | resistance +144 → +150         |  +0.59% |  +0.08% |  +0.54% |  +0.44% |  +0.19% |     +157.51% |
|  88 | Cruiser Hull Improvement      | 13 → 15 | resistance +91 → +105          |  +1.06% |  +1.32% |  +0.46% |  +0.95% |  +1.74% |     +158.58% |
|  89 | Advanced Engagement Algorithm | 17 → 50 | attack +17% → +50%             | +14.78% | +19.56% | +34.34% | +32.04% | +33.21% |     +174.50% |
|  90 | Anti-impact Material          | 8 → 10  | kinetic resistance +16% → +20% |  +0.84% |  +1.59% |  +0.54% |  +0.36% |  +0.22% |     +175.41% |
|  91 | Cruiser Hull Improvement      | 15 → 19 | resistance +105 → +133         |  +1.68% |  +2.75% |  +1.02% |  +2.11% |  +3.92% |     +177.21% |
|  92 | Anti-impact Material          | 10 → 11 | kinetic resistance +20% → +22% |  +0.41% |  +0.79% |  +0.27% |  +0.18% |  +0.11% |     +177.65% |
|  93 | Cruiser Hull Improvement      | 19 → 20 | resistance +133 → +140         |  +0.42% |  +0.68% |  +0.26% |  +0.52% |  +0.96% |     +178.10% |
|  94 | Anti-impact Material          | 11 → 12 | kinetic resistance +22% → +24% |  +0.41% |  +0.79% |  +0.26% |  +0.18% |  +0.11% |     +178.54% |
|  95 | Force Field Generate          | 17 → 19 | shield +35% → +41%             |  +0.76% |  +1.48% |  +2.07% |  +2.61% |  +2.18% |     +179.43% |
|  96 | Cruiser Hull Improvement      | 20 → 21 | resistance +140 → +147         |  +0.41% |  +0.68% |  +0.26% |  +0.53% |  +0.96% |     +179.87% |
|  97 | Anti-impact Material          | 12 → 13 | kinetic resistance +24% → +26% |  +0.41% |  +0.79% |  +0.26% |  +0.18% |  +0.11% |     +180.31% |
|  98 | Force Field Generate          | 19 → 21 | shield +41% → +47%             |  +0.76% |  +1.49% |  +2.07% |  +2.61% |  +2.19% |     +181.20% |
|  99 | Cruiser Hull Improvement      | 21 → 22 | resistance +147 → +154         |  +0.41% |  +0.69% |  +0.26% |  +0.54% |  +0.97% |     +181.64% |
| 100 | Force Field Generate          | 21 → 22 | shield +47% → +50%             |  +0.38% |  +0.75% |  +1.04% |  +1.31% |  +1.10% |     +182.09% |
| 101 | Anti-impact Material          | 13 → 14 | kinetic resistance +26% → +28% |  +0.40% |  +0.80% |  +0.26% |  +0.18% |  +0.11% |     +182.53% |
| 102 | Force Field Generate          | 22 → 23 | shield +50% → +53%             |  +0.37% |  +0.75% |  +1.04% |  +1.31% |  +1.10% |     +182.97% |
| 103 | Anti-impact Material          | 14 → 16 | kinetic resistance +28% → +32% |  +0.80% |  +1.59% |  +0.52% |  +0.35% |  +0.22% |     +183.85% |
| 104 | Force Field Generate          | 23 → 24 | shield +53% → +56%             |  +0.38% |  +0.75% |  +1.04% |  +1.31% |  +1.10% |     +184.29% |
| 105 | Anti-impact Material          | 16 → 17 | kinetic resistance +32% → +34% |  +0.39% |  +0.80% |  +0.26% |  +0.18% |  +0.11% |     +184.72% |
| 106 | Force Field Generate          | 24 → 25 | shield +56% → +59%             |  +0.38% |  +0.75% |  +1.04% |  +1.29% |  +1.10% |     +185.17% |
| 107 | Anti-impact Material          | 17 → 18 | kinetic resistance +34% → +36% |  +0.39% |  +0.80% |  +0.26% |  +0.18% |  +0.11% |     +185.60% |
| 108 | Force Field Generate          | 25 → 26 | shield +59% → +62%             |  +0.38% |  +0.76% |  +1.04% |  +1.26% |  +1.10% |     +186.04% |
| 109 | Anti-impact Material          | 18 → 19 | kinetic resistance +36% → +38% |  +0.39% |  +0.80% |  +0.25% |  +0.18% |  +0.11% |     +186.47% |
| 110 | Force Field Generate          | 26 → 27 | shield +62% → +65%             |  +0.37% |  +0.76% |  +1.04% |  +1.26% |  +1.10% |     +186.91% |
| 111 | Anti-impact Material          | 19 → 20 | kinetic resistance +38% → +40% |  +0.40% |  +0.80% |  +0.25% |  +0.18% |  +0.11% |     +187.34% |
| 112 | Force Field Generate          | 27 → 28 | shield +65% → +68%             |  +0.36% |  +0.76% |  +1.04% |  +1.26% |  +1.10% |     +187.77% |
| 113 | Anti-impact Material          | 20 → 21 | kinetic resistance +40% → +42% |  +0.40% |  +0.80% |  +0.25% |  +0.18% |  +0.11% |     +188.21% |
| 114 | Force Field Generate          | 28 → 29 | shield +68% → +71%             |  +0.35% |  +0.76% |  +1.04% |  +1.26% |  +1.10% |     +188.63% |
| 115 | Anti-impact Material          | 21 → 23 | kinetic resistance +42% → +46% |  +0.78% |  +1.59% |  +0.50% |  +0.35% |  +0.22% |     +189.49% |
| 116 | Force Field Generate          | 29 → 30 | shield +71% → +74%             |  +0.36% |  +0.76% |  +1.04% |  +1.26% |  +1.10% |     +189.92% |
| 117 | Anti-impact Material          | 23 → 24 | kinetic resistance +46% → +48% |  +0.39% |  +0.80% |  +0.25% |  +0.17% |  +0.11% |     +190.35% |
| 118 | Force Field Generate          | 30 → 31 | shield +74% → +77%             |  +0.35% |  +0.77% |  +1.04% |  +1.26% |  +1.10% |     +190.77% |
| 119 | Anti-impact Material          | 24 → 25 | kinetic resistance +48% → +50% |  +0.39% |  +0.80% |  +0.25% |  +0.17% |  +0.11% |     +191.20% |
| 120 | Force Field Generate          | 31 → 47 | shield +77% → +125%            |  +4.70% | +11.85% | +16.71% | +20.22% | +17.60% |     +197.13% |
| 121 | Battleship Hull Improvement   | 5 → 6   | resistance +40 → +48.5         |  +0.29% |  +0.64% |  +1.19% |  +1.36% |  +0.75% |     +197.48% |
| 122 | Force Field Generate          | 47 → 50 | shield +125% → +134%           |  +0.86% |  +2.04% |  +2.94% |  +3.80% |  +3.30% |     +198.55% |
| 123 | Battleship Hull Improvement   | 6 → 11  | resistance +48.5 → +91         |  +1.31% |  +3.19% |  +6.21% |  +6.83% |  +3.78% |     +200.23% |
| 124 | Cruiser Hull Improvement      | 22 → 23 | resistance +154 → +161         |  +0.21% |  +0.73% |  +0.28% |  +0.50% |  +1.06% |     +200.51% |
| 125 | Battleship Hull Improvement   | 11 → 13 | resistance +91 → +108          |  +0.48% |  +1.27% |  +2.38% |  +2.71% |  +1.38% |     +201.14% |
| 126 | Cruiser Hull Improvement      | 23 → 24 | resistance +161 → +168         |  +0.25% |  +0.73% |  +0.28% |  +0.50% |  +1.06% |     +201.44% |
| 127 | Battleship Hull Improvement   | 13 → 14 | resistance +108 → +116.5       |  +0.26% |  +0.64% |  +1.09% |  +1.35% |  +0.58% |     +201.77% |
| 128 | Cruiser Hull Improvement      | 24 → 25 | resistance +168 → +175         |  +0.21% |  +0.73% |  +0.28% |  +0.50% |  +1.06% |     +202.05% |
| 129 | Battleship Hull Improvement   | 14 → 25 | resistance +116.5 → +210       |  +1.16% |  +6.96% | +11.02% | +14.42% |  +6.38% |     +204.21% |
| 130 | Dimensional Ballistics        | 3 → 50  | kinetic attack +4.5% → +75%    |  +0.31% | +29.56% | +48.90% | +29.18% | +36.38% |     +209.10% |
| 131 | Frigate Hull Improvement      | 16 → 25 | resistance +70 → +115          |  +0.00% |  +2.77% |  +3.98% |  +0.89% |  +3.53% |     +209.50% |
| 132 | Uncontrollable Fusion Theory  | 5 → 50  | missile attack +7.5% → +75%    |  +0.00% |  +2.56% | +13.60% | +30.58% | +36.07% |     +210.44% |

All 473 levels: F1 +198.73%, F2 +262.12%, F3 +345.57%, F4 +339.90%, F5 +323.56%; weighted +210.44%.

## Not in the order

- Commanding Link: leadership: it changes which ships fit, not a fight (run optimize after levelling it)
