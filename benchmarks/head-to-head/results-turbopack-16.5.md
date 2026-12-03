# Build times, 2026-12-03 01:35

Median of 7 runs; least–most in brackets. G: instructions retired, all threads. MB: peak memory. Load average at the end: 8.18 5.56 3.91.

- **ours** (esb): `/home/jimmyhmiller/hlb/high-level-lang/out/bin-165/esb` --pipeline=full
- **ours-serial** (esb): `/home/jimmyhmiller/hlb/high-level-lang/out/bin-165/esb` 
- **esbuild** (esbuild): `/home/jimmyhmiller/hlb/high-level-lang/tests/node_modules/esbuild` 
- **turbopack** (turbopack): `/home/jimmyhmiller/hlb/bin/turbopack-cli-16.5.0` 
- **turbopack-watch** (turbopack): `/home/jimmyhmiller/hlb/bin/turbopack-cli-16.5.0` build-watch

## Summary

Each tool's median time as a multiple of esbuild's (lower is faster); the first column is esbuild's, in ms. A row is against esbuild's build of the same kind; esbuild has no persistent cache, so the cache rows are against its one-shot and the warm watcher's first build against its watcher's first build. Both rebuild rows are against its `rebuild()`, so its own edit → output shows what its polling watcher adds. Fastest in bold; – where the tool has no such mode.

### zod

| | esbuild (ms) | ours | ours-serial | turbopack | turbopack-watch |
|---|---|---|---|---|---|
| one-shot | **30** | 1.6× | 2.8× | 4.1× | – |
| one-shot --minify | **31** | 1.8× | 2.5× | 4.3× | – |
| cache: cold | 30 | **2.1×** | 3.0× | 4.2× | – |
| cache: warm, unchanged | 30 | **0.82×** | 0.99× | 1.1× | – |
| cache: warm, one edit | 30 | **1.1×** | 1.4× | 2.5× | – |
| watch: first build | 66 | **0.68×** | 1.2× | 1.7× | 1.7× |
| watch: first build, warm cache | 66 | **0.37×** | 0.41× | 0.63× | 0.40× |
| watch: rebuild, own time | 16 | 0.30× | **0.20×** | – | – |
| watch: rebuild, edit → output | 16 (7.3×) | 0.35× | **0.24×** | 1.2× | 2.8× |

### three

| | esbuild (ms) | ours | ours-serial | turbopack | turbopack-watch |
|---|---|---|---|---|---|
| one-shot | **68** | 1.5× | 1.9× | 2.3× | – |
| one-shot --minify | **69** | 1.8× | 2.4× | 2.8× | – |
| cache: cold | 68 | **1.7×** | 2.1× | 2.5× | – |
| cache: warm, unchanged | 68 | **0.36×** | 0.46× | 0.48× | – |
| cache: warm, one edit | 68 | **1.4×** | 1.7× | 2.1× | – |
| watch: first build | **100** | 1.2× | 1.1× | 1.6× | 1.7× |
| watch: first build, warm cache | 100 | **0.25×** | 0.28× | 0.45× | 0.25× |
| watch: rebuild, own time | **49** | 1.0× | 1.0× | – | – |
| watch: rebuild, edit → output | 49 (1.2×) | **1.1×** | 1.1× | 2.7× | 2.1× |

### datefns

| | esbuild (ms) | ours | ours-serial | turbopack | turbopack-watch |
|---|---|---|---|---|---|
| one-shot | **31** | 1.3× | 1.9× | 1.9× | – |
| one-shot --minify | **32** | 1.8× | 1.9× | 2.2× | – |
| cache: cold | 31 | **2.5×** | 2.9× | 2.6× | – |
| cache: warm, unchanged | 31 | 0.91× | **0.83×** | 1.1× | – |
| cache: warm, one edit | 31 | **1.3×** | 1.3× | 1.6× | – |
| watch: first build | 70 | **0.80×** | 1.1× | 0.96× | 0.99× |
| watch: first build, warm cache | 70 | 0.39× | **0.37×** | 0.48× | 0.42× |
| watch: rebuild, own time | 17 | 0.25× | **0.21×** | – | – |
| watch: rebuild, edit → output | 17 (2.0×) | 0.29× | **0.25×** | 0.79× | 1.2× |

### rx

| | esbuild (ms) | ours | ours-serial | turbopack | turbopack-watch |
|---|---|---|---|---|---|
| one-shot | **26** | 1.5× | 2.2× | 2.3× | – |
| one-shot --minify | **26** | 1.7× | 2.3× | 3.0× | – |
| cache: cold | 26 | **2.7×** | 3.4× | 3.1× | – |
| cache: warm, unchanged | 26 | **1.0×** | 1.2× | 1.4× | – |
| cache: warm, one edit | 26 | **1.4×** | 1.8× | 2.2× | – |
| watch: first build | 59 | **0.91×** | 1.3× | 1.3× | 1.1× |
| watch: first build, warm cache | 59 | **0.45×** | 0.46× | 0.67× | 0.48× |
| watch: rebuild, own time | 11 | 0.27× | **0.18×** | – | – |
| watch: rebuild, edit → output | 11 (1.7×) | 0.33× | **0.23×** | 1.2× | 2.1× |

### manyzod

| | esbuild (ms) | ours | ours-serial | turbopack | turbopack-watch |
|---|---|---|---|---|---|
| one-shot | **123** | 1.2× | 4.7× | 5.1× | – |
| one-shot --minify | **98** | 2.3× | 6.9× | 12× | – |
| cache: cold | 123 | **3.0×** | 6.0× | 6.4× | – |
| cache: warm, unchanged | 123 | 0.29× | **0.29×** | 0.47× | – |
| cache: warm, one edit | 123 | 1.1× | **1.1×** | 4.1× | – |
| watch: first build | **142** | 2.2× | 5.0× | 4.5× | 4.7× |
| watch: first build, warm cache | 142 | **0.23×** | 0.27× | 1.6× | 0.33× |
| watch: rebuild, own time | 80 | 0.19× | **0.16×** | – | – |
| watch: rebuild, edit → output | 80 (2.4×) | 0.21× | **0.19×** | 0.27× | 6.6× |

### large

| | esbuild (ms) | ours | ours-serial | turbopack | turbopack-watch |
|---|---|---|---|---|---|
| one-shot | **317** | 1.2× | 2.6× | 7.5× | – |
| one-shot --minify | **284** | 2.0× | 3.7× | 9.1× | – |
| cache: cold | 317 | **5.1×** | 7.0× | 9.7× | – |
| cache: warm, unchanged | 317 | 0.31× | 0.31× | **0.29×** | – |
| cache: warm, one edit | 317 | 1.7× | **1.7×** | 7.9× | – |
| watch: first build | **318** | 4.7× | 7.2× | 4.3× | 8.3× |
| watch: first build, warm cache | 318 | 0.28× | 0.31× | 0.60× | **0.22×** |
| watch: rebuild, own time | 265 | 0.30× | **0.27×** | – | – |
| watch: rebuild, edit → output | 265 (1.2×) | 0.35× | 0.34× | **0.28×** | 6.4× |

## Ours against turbopack

Our time as a multiple of turbopack's: below 1× ours is faster. Each cell is the faster of ours or ours-serial; † where that is ours-serial, against the faster of turbopack or turbopack-watch; ‡ where that is turbopack-watch. – where turbopack has no such mode or never shows the edit.

| | zod | three | datefns | rx | manyzod | large |
|---|---|---|---|---|---|---|
| one-shot | 0.39× | 0.66× | 0.69× | 0.64× | 0.23× | 0.16× |
| one-shot --minify | 0.42× | 0.65× | 0.84× | 0.58× | 0.19× | 0.22× |
| cache: cold | 0.50× | 0.67× | 0.94× | 0.86× | 0.47× | 0.53× |
| cache: warm, unchanged | 0.77× | 0.76× | 0.79×† | 0.72× | 0.63×† | 1.1× |
| cache: warm, one edit | 0.43× | 0.68× | 0.81× | 0.65× | 0.26×† | 0.21×† |
| watch: first build | 0.41× | 0.67×† | 0.84× | 0.82×‡ | 0.48× | 1.1× |
| watch: first build, warm cache | 0.92×‡ | 0.98×‡ | 0.86×†‡ | 0.94×‡ | 0.69×‡ | 1.3×‡ |
| watch: rebuild, edit → output | 0.20×† | 0.52×‡ | 0.32×† | 0.19×† | 0.71×† | 1.2×† |


## zod

| | ours | ours-serial | esbuild | turbopack | turbopack-watch |
|---|---|---|---|---|---|
| one-shot | 48 ms (42–78) · 2.39 G · 66 MB | 86 ms (73–113) · 0.54 G · 40 MB | 30 ms (29–42) · 0.43 G · 48 MB | 123 ms (104–132) · 1.27 G · 249 MB | – |
| one-shot --minify | 57 ms (53–57) · 3.26 G · 66 MB | 78 ms (75–102) · 0.63 G · 39 MB | 31 ms (30–33) · 0.44 G · 47 MB | 135 ms (126–198) · 1.55 G · 250 MB | – |
| cache: cold | 63 ms (57–65) · 1.84 G · 109 MB | 90 ms (87–116) · 0.65 G · 100 MB | – | 126 ms (119–198) · 1.78 G · 270 MB | – |
| cache: warm, unchanged | 25 ms (23–28) · 0.09 G · 44 MB | 30 ms (25–31) · 0.09 G · 44 MB | – | 32 ms (31–33) · 0.11 G · 141 MB | – |
| cache: warm, one edit | 33 ms (32–45) · 0.50 G · 64 MB | 44 ms (37–58) · 0.20 G · 64 MB | – | 77 ms (71–94) · 0.50 G · 199 MB | – |
| watch: first build | 31 ms build · 45 ms (44–48) · 2.13 G · 85 MB · 2639 answers | 60 ms build · 79 ms (76–86) · 0.60 G · 76 MB · 2639 answers | 23 ms build · 66 ms (61–72) · 0.98 G · 49 MB | 111 ms (102–112) · 1.97 G · 259 MB | 113 ms (110–134) · 1.52 G · 256 MB |
| watch: first build, warm cache | 0 ms build · 24 ms (22–31) · 0.11 G · 47 MB · 0 answers | 0 ms build · 27 ms (22–29) · 0.11 G · 47 MB · 0 answers | – | 42 ms (40–43) · 0.23 G · 191 MB | 26 ms (25–32) · 0.10 G · 147 MB |
| watch: rebuild, own time | 4.8 ms (4.1–19.3) · 23 answers | 3.2 ms (3.1–15.6) · 23 answers | 15.9 ms (14.1–17.9) | – | – |
| watch: rebuild, edit → output | 5.6 ms (4.8–20.9) | 3.8 ms (3.7–16.4) | 116.6 ms (16.4–120.3) | 18.8 ms (17.5–30.2) | 44.5 ms (38.4–75.3) |

## three

| | ours | ours-serial | esbuild | turbopack | turbopack-watch |
|---|---|---|---|---|---|
| one-shot | 104 ms (100–131) · 6.91 G · 96 MB | 129 ms (126–149) · 0.97 G · 78 MB | 68 ms (58–81) · 0.49 G · 48 MB | 158 ms (141–192) · 1.00 G · 179 MB | – |
| one-shot --minify | 128 ms (125–129) · 9.02 G · 96 MB | 166 ms (160–185) · 1.28 G · 79 MB | 69 ms (66–76) · 0.54 G · 47 MB | 195 ms (187–233) · 1.49 G · 180 MB | – |
| cache: cold | 113 ms (111–119) · 6.45 G · 159 MB | 146 ms (136–162) · 0.92 G · 126 MB | – | 169 ms (165–175) · 1.16 G · 205 MB | – |
| cache: warm, unchanged | 25 ms (21–28) · 0.09 G · 44 MB | 31 ms (31–32) · 0.09 G · 44 MB | – | 32 ms (32–35) · 0.09 G · 130 MB | – |
| cache: warm, one edit | 97 ms (85–98) · 0.91 G · 145 MB | 114 ms (101–122) · 0.76 G · 121 MB | – | 141 ms (112–188) · 1.09 G · 209 MB | – |
| watch: first build | 104 ms build · 123 ms (116–126) · 10.87 G · 126 MB · 237 answers | 91 ms build · 110 ms (103–122) · 0.83 G · 94 MB · 237 answers | 54 ms build · 100 ms (86–108) · 0.94 G · 53 MB | 163 ms (139–177) · 1.03 G · 184 MB | 170 ms (132–195) · 1.00 G · 179 MB |
| watch: first build, warm cache | 0 ms build · 24 ms (24–33) · 0.12 G · 55 MB · 0 answers | 0 ms build · 28 ms (26–37) · 0.12 G · 54 MB · 0 answers | – | 45 ms (41–50) · 0.16 G · 143 MB | 25 ms (24–32) · 0.09 G · 128 MB |
| watch: rebuild, own time | 51.1 ms (47.8–64.9) · 47 answers | 50.6 ms (48.5–60.9) · 47 answers | 48.7 ms (45.2–53.4) | – | – |
| watch: rebuild, edit → output | 54.0 ms (50.9–67.3) | 54.3 ms (51.6–64.8) | 58.7 ms (50.8–152.1) | 133.4 ms (127.3–158.4) | 104.4 ms (99.9–124.6) |

## datefns

| | ours | ours-serial | esbuild | turbopack | turbopack-watch |
|---|---|---|---|---|---|
| one-shot | 41 ms (39–62) · 1.53 G · 44 MB | 59 ms (51–74) · 0.31 G · 28 MB | 31 ms (30–48) · 0.37 G · 42 MB | 59 ms (57–90) · 0.59 G · 168 MB | – |
| one-shot --minify | 59 ms (53–73) · 3.13 G · 42 MB | 61 ms (54–63) · 0.35 G · 29 MB | 32 ms (30–34) · 0.39 G · 42 MB | 71 ms (70–78) · 0.67 G · 169 MB | – |
| cache: cold | 77 ms (76–100) · 2.48 G · 97 MB | 90 ms (85–92) · 0.62 G · 91 MB | – | 82 ms (79–87) · 0.92 G · 214 MB | – |
| cache: warm, unchanged | 28 ms (26–30) · 0.10 G · 45 MB | 26 ms (23–29) · 0.10 G · 45 MB | – | 33 ms (32–36) · 0.12 G · 155 MB | – |
| cache: warm, one edit | 40 ms (34–52) · 0.57 G · 64 MB | 41 ms (38–46) · 0.22 G · 64 MB | – | 49 ms (46–74) · 0.24 G · 189 MB | – |
| watch: first build | 41 ms build · 56 ms (52–58) · 2.84 G · 87 MB · 8003 answers | 60 ms build · 77 ms (75–82) · 0.62 G · 82 MB · 8003 answers | 26 ms build · 70 ms (67–72) · 0.79 G · 49 MB | 67 ms (66–74) · 0.87 G · 181 MB | 69 ms (66–94) · 0.74 G · 168 MB |
| watch: first build, warm cache | 0 ms build · 27 ms (22–33) · 0.14 G · 49 MB · 0 answers | 0 ms build · 26 ms (23–34) · 0.13 G · 49 MB · 0 answers | – | 33 ms (32–34) · 0.17 G · 177 MB | 30 ms (28–31) · 0.13 G · 156 MB |
| watch: rebuild, own time | 4.2 ms (3.7–22.6) · 23 answers | 3.5 ms (3.1–18.1) · 23 answers | 16.7 ms (15.7–17.2) | – | – |
| watch: rebuild, edit → output | 4.9 ms (4.1–24.6) | 4.3 ms (3.7–19.9) | 32.6 ms (18.7–301.1) | 13.2 ms (12.7–18.4) | 19.5 ms (18.6–20.2) |

## rx

| | ours | ours-serial | esbuild | turbopack | turbopack-watch |
|---|---|---|---|---|---|
| one-shot | 38 ms (37–52) · 1.55 G · 48 MB | 56 ms (49–77) · 0.28 G · 27 MB | 26 ms (25–45) · 0.30 G · 39 MB | 59 ms (56–93) · 0.37 G · 162 MB | – |
| one-shot --minify | 45 ms (41–46) · 1.83 G · 48 MB | 60 ms (51–63) · 0.31 G · 28 MB | 26 ms (24–28) · 0.31 G · 39 MB | 77 ms (68–80) · 0.45 G · 162 MB | – |
| cache: cold | 70 ms (66–74) · 2.24 G · 90 MB | 89 ms (83–94) · 0.50 G · 84 MB | – | 81 ms (80–84) · 0.54 G · 199 MB | – |
| cache: warm, unchanged | 26 ms (26–28) · 0.10 G · 44 MB | 31 ms (28–34) · 0.10 G · 44 MB | – | 37 ms (36–40) · 0.09 G · 146 MB | – |
| cache: warm, one edit | 36 ms (34–43) · 0.56 G · 62 MB | 47 ms (43–56) · 0.21 G · 62 MB | – | 56 ms (52–72) · 0.23 G · 182 MB | – |
| watch: first build | 37 ms build · 53 ms (49–56) · 2.70 G · 78 MB · 7167 answers | 55 ms build · 76 ms (71–89) · 0.51 G · 72 MB · 7167 answers | 20 ms build · 59 ms (55–65) · 0.70 G · 49 MB | 77 ms (76–81) · 0.60 G · 174 MB | 65 ms (64–79) · 0.44 G · 166 MB |
| watch: first build, warm cache | 0 ms build · 27 ms (25–33) · 0.13 G · 47 MB · 0 answers | 0 ms build · 27 ms (26–38) · 0.13 G · 48 MB · 0 answers | – | 39 ms (39–41) · 0.14 G · 170 MB | 28 ms (27–29) · 0.09 G · 144 MB |
| watch: rebuild, own time | 3.0 ms (2.8–20.2) · 23 answers | 2.0 ms (1.3–16.7) · 23 answers | 11.3 ms (10.8–11.8) | – | – |
| watch: rebuild, edit → output | 3.7 ms (3.1–21.3) | 2.6 ms (2.0–18.4) | 18.6 ms (15.3–499.9) | 13.2 ms (13.1–16.5) | 23.5 ms (22.6–23.9) |

## manyzod

| | ours | ours-serial | esbuild | turbopack | turbopack-watch |
|---|---|---|---|---|---|
| one-shot | 145 ms (138–175) · 10.20 G · 374 MB | 578 ms (565–640) · 6.08 G · 311 MB | 123 ms (107–146) · 4.77 G · 341 MB | 621 ms (584–638) · 14.52 G · 528 MB | – |
| one-shot --minify | 229 ms (212–249) · 21.34 G · 383 MB | 681 ms (670–695) · 7.02 G · 316 MB | 98 ms (98–102) · 4.73 G · 316 MB | 1193 ms (1140–1247) · 17.22 G · 541 MB | – |
| cache: cold | 369 ms (359–398) · 16.88 G · 756 MB | 734 ms (724–749) · 6.50 G · 671 MB | – | 787 ms (776–847) · 19.49 G · 585 MB | – |
| cache: warm, unchanged | 36 ms (33–39) · 0.38 G · 98 MB | 36 ms (34–39) · 0.38 G · 98 MB | – | 57 ms (51–75) · 0.38 G · 238 MB | – |
| cache: warm, one edit | 137 ms (129–194) · 4.49 G · 265 MB | 130 ms (127–203) · 1.39 G · 256 MB | – | 503 ms (483–627) · 5.41 G · 463 MB | – |
| watch: first build | 285 ms build · 305 ms (280–312) · 20.01 G · 818 MB · 30045 answers | 683 ms build · 703 ms (687–714) · 6.51 G · 713 MB · 30045 answers | 105 ms build · 142 ms (132–147) · 7.59 G · 49 MB | 631 ms (601–675) · 20.13 G · 521 MB | 664 ms (625–722) · 16.97 G · 534 MB |
| watch: first build, warm cache | 1 ms build · 32 ms (31–93) · 0.50 G · 125 MB · 0 answers | 1 ms build · 38 ms (30–125) · 0.50 G · 125 MB · 0 answers | – | 224 ms (210–228) · 1.58 G · 345 MB | 47 ms (40–50) · 0.38 G · 232 MB |
| watch: rebuild, own time | 15.1 ms (13.0–117.1) · 34 answers | 13.0 ms (12.5–127.4) · 34 answers | 80.0 ms (75.1–91.9) | – | – |
| watch: rebuild, edit → output | 17.0 ms (15.7–124.1) | 15.2 ms (14.3–134.6) | 195.3 ms (185.3–630.4) | 21.4 ms (20.9–154.5) | 527.8 ms (453.8–579.5) |

## large

| | ours | ours-serial | esbuild | turbopack | turbopack-watch |
|---|---|---|---|---|---|
| one-shot | 389 ms (370–456) · 20.14 G · 601 MB | 825 ms (795–852) · 8.03 G · 398 MB | 317 ms (308–340) · 6.76 G · 456 MB | 2392 ms (2206–2572) · 46.56 G · 1045 MB | – |
| one-shot --minify | 561 ms (543–627) · 28.24 G · 490 MB | 1044 ms (1000–1450) · 9.35 G · 452 MB | 284 ms (280–296) · 6.78 G · 457 MB | 2587 ms (2432–2706) · 48.04 G · 1055 MB | – |
| cache: cold | 1623 ms (1589–2122) · 68.26 G · 1448 MB | 2221 ms (2185–2264) · 22.54 G · 1359 MB | – | 3064 ms (2972–3153) · 70.47 G · 1254 MB | – |
| cache: warm, unchanged | 97 ms (90–108) · 1.66 G · 269 MB | 100 ms (89–107) · 1.66 G · 269 MB | – | 92 ms (86–183) · 1.90 G · 285 MB | – |
| cache: warm, one edit | 541 ms (533–860) · 16.06 G · 765 MB | 524 ms (510–829) · 5.89 G · 757 MB | – | 2499 ms (2416–2666) · 27.77 G · 1108 MB | – |
| watch: first build | 1469 ms build · 1488 ms (1433–1523) · 77.12 G · 2157 MB · 305193 answers | 2277 ms build · 2296 ms (2269–2330) · 25.05 G · 1963 MB · 305193 answers | 282 ms build · 318 ms (306–471) · 9.01 G · 49 MB | 1382 ms (1347–1423) · 62.38 G · 899 MB | 2637 ms (2631–2927) · 60.15 G · 1168 MB |
| watch: first build, warm cache | 1 ms build · 89 ms (88–424) · 1.99 G · 298 MB · 0 answers | 1 ms build · 99 ms (80–415) · 2.02 G · 298 MB · 0 answers | – | 192 ms (181–211) · 5.34 G · 493 MB | 71 ms (69–76) · 1.93 G · 291 MB |
| watch: rebuild, own time | 79.5 ms (71.0–729.4) · 22 answers | 72.0 ms (70.8–707.8) · 22 answers | 264.7 ms (256.0–268.2) | – | – |
| watch: rebuild, edit → output | 92.6 ms (83.4–763.3) | 89.6 ms (83.8–741.3) | 313.9 ms (307.8–735.4) | 73.8 ms (70.4–129.8) | 1699.5 ms (1618.6–1780.7) |
