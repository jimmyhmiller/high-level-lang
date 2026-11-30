# Build times, 2026-11-29 17:48

Median of 7 runs; least–most in brackets. G: instructions retired, all threads. MB: peak memory. Load average at the end: 3.03 6.14 6.04; large: 7.04 6.51 6.51; ours-serial: 2.03 3.29 5.02.

- **ours** (esb): `/home/jimmyhmiller/hlb/high-level-lang/out/bin-o3/esb` --pipeline=full
- **ours-serial** (esb): `/home/jimmyhmiller/hlb/high-level-lang/out/bin-o3/esb` 
- **esbuild** (esbuild): `/home/jimmyhmiller/hlb/high-level-lang/tests/node_modules/esbuild` 
- **turbopack** (turbopack): `/home/jimmyhmiller/hlb/bin/turbopack-cli-cache` 
- **vite** (vite): `/home/jimmyhmiller/hlb/high-level-lang/benchmarks/bundlers/node_modules/vite` 
- **rolldown** (rolldown): `/home/jimmyhmiller/hlb/high-level-lang/benchmarks/bundlers/node_modules/rolldown` 
- **rspack** (rspack): `/home/jimmyhmiller/hlb/high-level-lang/benchmarks/bundlers/node_modules/@rspack/core` 
- **webpack** (webpack): `/home/jimmyhmiller/hlb/high-level-lang/benchmarks/bundlers/node_modules/webpack` 
- **bun** (bun): `/home/jimmyhmiller/.bun/bin/bun` 

## Summary

Each tool's median time as a multiple of esbuild's (lower is faster); the first column is esbuild's, in ms. A row is against esbuild's build of the same kind; esbuild has no persistent cache, so the cache rows are against its one-shot and the warm watcher's first build against its watcher's first build. Both rebuild rows are against its `rebuild()`, so its own edit → output shows what its polling watcher adds. Fastest in bold; – where the tool has no such mode.

### zod

| | esbuild (ms) | ours | ours-serial | turbopack | vite | rolldown | rspack | webpack | bun |
|---|---|---|---|---|---|---|---|---|---|
| one-shot | 30 | 1.7× | 2.8× | 5.1× | 4.9× | 2.7× | 3.5× | 14× | **0.81×** |
| one-shot --minify | 30 | 1.9× | 2.9× | 5.7× | 4.7× | 2.9× | 4.9× | 32× | **0.79×** |
| cache: cold | 30 | **2.4×** | 3.5× | 5.4× | – | – | 4.0× | 21× | – |
| cache: warm, unchanged | 30 | **1.2×** | 1.4× | 1.2× | – | – | 3.2× | 9.7× | – |
| cache: warm, one edit | 30 | **1.4×** | 1.6× | 3.6× | – | – | 3.3× | 13× | – |
| watch: first build | 69 | 0.80× | 1.2× | 2.0× | 2.0× | 1.1× | 1.4× | 6.3× | **0.38×** |
| watch: first build, warm cache | 69 | **0.45×** | 0.48× | 0.69× | – | – | 1.5× | 4.1× | – |
| watch: rebuild, own time | 17 | 0.59× | **0.24×** | 0.72× | 1.2× | 0.60× | 1.3× | 6.1× | – |
| watch: rebuild, edit → output | 17 (7.3×) | 0.63× | **0.30×** | 1.1× | 1.5× | 0.84× | 1.6× | 6.3× | – |

### three

| | esbuild (ms) | ours | ours-serial | turbopack | vite | rolldown | rspack | webpack | bun |
|---|---|---|---|---|---|---|---|---|---|
| one-shot | 102 | 1.1× | 1.3× | 4.0× | 2.0× | 0.93× | 1.3× | 4.4× | **0.47×** |
| one-shot --minify | 109 | 1.2× | 1.6× | 5.2× | 1.9× | 0.86× | 1.9× | 12× | **0.48×** |
| cache: cold | 102 | 1.3× | 1.3× | 4.8× | – | – | **1.2×** | 5.8× | – |
| cache: warm, unchanged | 102 | **0.36×** | 0.41× | 0.74× | – | – | 0.94× | 2.5× | – |
| cache: warm, one edit | 102 | 0.64× | 0.81× | **0.56×** | – | – | 1.1× | 3.5× | – |
| watch: first build | 142 | 0.97× | 0.78× | 3.1× | 1.2× | 0.65× | 0.75× | 3.1× | **0.33×** |
| watch: first build, warm cache | 142 | **0.23×** | 0.26× | 0.56× | – | – | 0.71× | 1.7× | – |
| watch: rebuild, own time | 92 | 0.62× | 0.21× | **0.07×** | 0.69× | 0.43× | 0.50× | 1.4× | – |
| watch: rebuild, edit → output | 92 (2.0×) | 0.64× | **0.24×** | – | 0.74× | 0.49× | 0.54× | 1.4× | – |

### datefns

| | esbuild (ms) | ours | ours-serial | turbopack | vite | rolldown | rspack | webpack | bun |
|---|---|---|---|---|---|---|---|---|---|
| one-shot | 32 | 1.2× | 1.9× | 2.7× | 5.3× | 2.3× | 3.5× | 11× | **0.75×** |
| one-shot --minify | 33 | 1.7× | 1.9× | 3.1× | 4.3× | 2.3× | 3.6× | 19× | **0.70×** |
| cache: cold | 32 | **2.7×** | 3.0× | 3.5× | – | – | 4.0× | 17× | – |
| cache: warm, unchanged | 32 | **1.2×** | 1.4× | 1.4× | – | – | 4.4× | 9.0× | – |
| cache: warm, one edit | 32 | **1.5×** | 1.9× | 2.2× | – | – | 4.6× | 11× | – |
| watch: first build | 72 | 0.94× | 1.2× | 1.3× | 2.0× | 0.99× | 1.5× | 4.9× | **0.38×** |
| watch: first build, warm cache | 72 | **0.45×** | 0.48× | 0.64× | – | – | 1.5× | 3.8× | – |
| watch: rebuild, own time | 17 | 0.98× | 0.50× | **0.48×** | 0.84× | 0.54× | 1.9× | 4.2× | – |
| watch: rebuild, edit → output | 17 (1.3×) | 1.0× | **0.53×** | 0.86× | 1.0× | 0.75× | 2.1× | 4.5× | – |

### rx

| | esbuild (ms) | ours | ours-serial | turbopack | vite | rolldown | rspack | webpack | bun |
|---|---|---|---|---|---|---|---|---|---|
| one-shot | 29 | 1.2× | 1.9× | 2.9× | 5.7× | 2.5× | 3.0× | 10× | **0.71×** |
| one-shot --minify | 30 | 1.4× | 2.0× | 3.4× | 4.9× | 2.5× | 3.3× | 17× | **0.64×** |
| cache: cold | 29 | **2.7×** | 2.8× | 3.7× | – | – | 3.4× | 15× | – |
| cache: warm, unchanged | 29 | 1.3× | **1.2×** | 1.4× | – | – | 3.1× | 9.0× | – |
| cache: warm, one edit | 29 | **1.5×** | 1.7× | 2.6× | – | – | 3.3× | 11× | – |
| watch: first build | 60 | 1.0× | 1.2× | 1.5× | 2.3× | 1.2× | 1.3× | 4.9× | **0.38×** |
| watch: first build, warm cache | 60 | 0.55× | **0.54×** | 0.78× | – | – | 1.3× | 4.2× | – |
| watch: rebuild, own time | 11 | 1.3× | **0.53×** | 0.69× | 1.1× | 0.71× | 1.2× | 3.9× | – |
| watch: rebuild, edit → output | 11 (10×) | 1.3× | **0.59×** | 1.3× | 1.4× | 1.0× | 1.4× | 4.3× | – |

### manyzod

| | esbuild (ms) | ours | ours-serial | turbopack | vite | rolldown | rspack | webpack | bun |
|---|---|---|---|---|---|---|---|---|---|
| one-shot | 115 | 1.4× | 5.2× | 8.4× | 2.3× | 0.98× | 1.5× | 13× | **0.61×** |
| one-shot --minify | 103 | 2.1× | 6.8× | 17× | 2.2× | 1.5× | 4.6× | 60× | **0.54×** |
| cache: cold | 115 | 3.5× | 6.7× | 10× | – | – | **1.6×** | 16× | – |
| cache: warm, unchanged | 115 | 0.89× | 1.0× | **0.56×** | – | – | 1.3× | 6.0× | – |
| cache: warm, one edit | 115 | 1.6× | 1.7× | 7.7× | – | – | **1.5×** | 9.4× | – |
| watch: first build | 141 | 2.5× | 5.1× | 5.6× | 1.5× | 0.83× | 1.1× | 21× | **0.45×** |
| watch: first build, warm cache | 141 | **0.57×** | 0.64× | 1.6× | – | – | 0.97× | 8.9× | – |
| watch: rebuild, own time | 81 | 0.63× | 0.41× | **0.21×** | 1.1× | 0.54× | 1.4× | 16× | – |
| watch: rebuild, edit → output | 81 (2.5×) | 0.66× | 0.43× | **0.31×** | 1.2× | 0.59× | 1.4× | 16× | – |

### large

| | esbuild (ms) | ours | ours-serial | turbopack | vite | rolldown | rspack | webpack | bun |
|---|---|---|---|---|---|---|---|---|---|
| one-shot | 333 | 1.2× | 2.5× | 11× | 1.1× | 0.72× | 1.5× | 8.9× | **0.59×** |
| one-shot --minify | 308 | 1.8× | 3.3× | 26× | 1.1× | 0.92× | 18× | 21× | **0.62×** |
| cache: cold | 333 | 6.1× | 6.7× | 11× | – | – | **1.7×** | 14× | – |
| cache: warm, unchanged | 333 | 1.3× | 1.3× | **0.30×** | – | – | 1.1× | 5.9× | – |
| cache: warm, one edit | 333 | 2.8× | 2.4× | 8.8× | – | – | **1.2×** | 10× | – |
| watch: first build | 360 | 6.4× | 6.7× | 4.3× | 1.2× | 0.98× | 1.4× | 8.7× | **0.60×** |
| watch: first build, warm cache | 360 | 1.4× | 0.80× | **0.57×** | – | – | 0.97× | 5.7× | – |
| watch: rebuild, own time | 301 | 2.3× | 1.2× | **0.31×** | 0.80× | 0.56× | 2.0× | 7.3× | 0.62× |
| watch: rebuild, edit → output | 301 (1.4×) | 2.4× | 1.2× | **0.36×** | 0.82× | 0.57× | 2.0× | 7.3× | 0.73× |

## Ours against turbopack

Our time as a multiple of turbopack's: below 1× ours is faster. Each cell is the faster of ours or ours-serial; † where that is ours-serial. – where turbopack has no such mode or never shows the edit.

| | zod | three | datefns | rx | manyzod | large |
|---|---|---|---|---|---|---|
| one-shot | 0.33× | 0.27× | 0.46× | 0.42× | 0.16× | 0.10× |
| one-shot --minify | 0.33× | 0.22× | 0.55× | 0.41× | 0.13× | 0.07× |
| cache: cold | 0.45× | 0.26× | 0.77× | 0.74× | 0.34× | 0.55× |
| cache: warm, unchanged | 0.96× | 0.48× | 0.89× | 0.86×† | 1.6× | 4.2×† |
| cache: warm, one edit | 0.40× | 1.1× | 0.67× | 0.59× | 0.21× | 0.27×† |
| watch: first build | 0.40× | 0.25×† | 0.72× | 0.68× | 0.44× | 1.5× |
| watch: first build, warm cache | 0.66× | 0.40× | 0.71× | 0.70×† | 0.35× | 1.4×† |
| watch: rebuild, own time | 0.33×† | 2.9×† | 1.0×† | 0.77×† | 2.0×† | 3.9×† |
| watch: rebuild, edit → output | 0.26×† | – | 0.61×† | 0.47×† | 1.4×† | 3.5×† |


## zod

| | ours | ours-serial | esbuild | turbopack | vite | rolldown | rspack | webpack | bun |
|---|---|---|---|---|---|---|---|---|---|
| one-shot | 50 ms (39–58) · 2.32 G · 65 MB | 84 ms (75–105) · 0.54 G · 39 MB | 30 ms (29–47) · 0.43 G · 47 MB | 151 ms (135–191) · 1.54 G · 176 MB | 145 ms (140–194) · 1.54 G · 344 MB | 80 ms (79–98) · 0.67 G · 301 MB | 105 ms (103–125) · 0.93 G · 128 MB | 432 ms (414–579) · 7.08 G · 129 MB | 24 ms (23–41) · 0.15 G · 36 MB |
| one-shot --minify | 57 ms (51–60) · 3.17 G · 66 MB | 89 ms (81–114) · 0.62 G · 38 MB | 30 ms (29–31) · 0.43 G · 45 MB | 173 ms (162–187) · 1.81 G · 181 MB | 142 ms (138–174) · 1.56 G · 343 MB | 87 ms (86–111) · 0.70 G · 311 MB | 147 ms (142–150) · 1.22 G · 140 MB | 960 ms (942–990) · 20.47 G · 231 MB | 24 ms (23–25) · 0.16 G · 36 MB |
| cache: cold | 72 ms (69–75) · 3.21 G · 117 MB | 106 ms (97–111) · 0.66 G · 98 MB | – | 161 ms (156–198) · 2.14 G · 186 MB | – | – | 121 ms (103–124) · 1.05 G · 137 MB | 628 ms (598–685) · 9.80 G · 168 MB | – |
| cache: warm, unchanged | 35 ms (35–37) · 0.15 G · 48 MB | 41 ms (39–42) · 0.15 G · 48 MB | – | 36 ms (32–37) · 0.17 G · 78 MB | – | – | 94 ms (93–96) · 0.92 G · 121 MB | 290 ms (278–311) · 3.50 G · 125 MB | – |
| cache: warm, one edit | 43 ms (41–55) · 0.60 G · 66 MB | 48 ms (45–54) · 0.25 G · 65 MB | – | 106 ms (103–117) · 0.75 G · 157 MB | – | – | 99 ms (98–112) · 0.94 G · 124 MB | 382 ms (377–441) · 5.33 G · 138 MB | – |
| watch: first build | 40 ms build · 56 ms (52–60) · 3.81 G · 92 MB · 2639 answers | 62 ms build · 80 ms (78–83) · 0.60 G · 75 MB · 2639 answers | 25 ms build · 69 ms (68–71) · 1.00 G · 49 MB | 140 ms (130–154) · 2.59 G · 208 MB | 35 ms build · 142 ms (134–150) · 1.55 G · 337 MB | 20 ms build · 76 ms (69–76) · 0.68 G · 304 MB | 31 ms build · 95 ms (85–105) · 1.01 G · 130 MB | 287 ms build · 437 ms (426–497) · 7.06 G · 129 MB | 8 ms build · 27 ms (22–29) · 0.15 G · 36 MB |
| watch: first build, warm cache | 0 ms build · 31 ms (27–35) · 0.18 G · 51 MB · 0 answers | 0 ms build · 33 ms (30–39) · 0.18 G · 51 MB · 0 answers | – | 48 ms (46–52) · 0.31 G · 95 MB | – | – | 34 ms build · 101 ms (99–108) · 0.99 G · 123 MB | 135 ms build · 288 ms (273–315) · 3.53 G · 125 MB | – |
| watch: rebuild, own time | 9.7 ms (8.7–21.2) · 23 answers | 3.9 ms (3.2–16.1) · 23 answers | 16.6 ms (16.0–19.1) | 12.0 ms (10.9–19.0) | 20.0 ms (18.0–21.0) | 10.0 ms (9.0–11.0) | 22.0 ms (21.0–24.0) | 101.0 ms (78.0–121.0) | – |
| watch: rebuild, edit → output | 10.4 ms (9.4–21.4) | 5.0 ms (3.8–16.6) | 120.5 ms (118.8–206.5) | 18.9 ms (18.2–34.2) | 24.6 ms (22.2–26.0) | 14.0 ms (12.0–15.5) | 26.0 ms (23.6–28.2) | 104.3 ms (82.5–126.1) | – |

- bun: rebuild not measured: bun build --watch never rebuilt after an edit to a file under node_modules

## three

| | ours | ours-serial | esbuild | turbopack | vite | rolldown | rspack | webpack | bun |
|---|---|---|---|---|---|---|---|---|---|
| one-shot | 110 ms (97–137) · 7.96 G · 95 MB | 133 ms (129–164) · 0.97 G · 78 MB | 102 ms (99–113) · 0.49 G · 46 MB | 406 ms (251–449) · 1.54 G · 261 MB | 206 ms (179–215) · 1.80 G · 189 MB | 95 ms (83–105) · 0.64 G · 157 MB | 138 ms (134–156) · 0.83 G · 130 MB | 445 ms (433–542) · 8.81 G · 151 MB | 48 ms (43–64) · 0.21 G · 39 MB |
| one-shot --minify | 125 ms (122–143) · 10.42 G · 95 MB | 168 ms (158–180) · 1.28 G · 79 MB | 109 ms (107–125) · 0.54 G · 45 MB | 563 ms (374–627) · 2.07 G · 261 MB | 202 ms (175–211) · 1.83 G · 189 MB | 93 ms (89–116) · 0.69 G · 158 MB | 205 ms (172–207) · 1.48 G · 152 MB | 1336 ms (1292–1417) · 31.50 G · 301 MB | 53 ms (49–57) · 0.23 G · 38 MB |
| cache: cold | 128 ms (124–174) · 7.52 G · 166 MB | 137 ms (128–160) · 0.92 G · 125 MB | – | 488 ms (263–554) · 1.74 G · 257 MB | – | – | 121 ms (117–124) · 0.94 G · 139 MB | 590 ms (586–613) · 11.06 G · 182 MB | – |
| cache: warm, unchanged | 36 ms (35–38) · 0.16 G · 49 MB | 42 ms (41–44) · 0.16 G · 49 MB | – | 75 ms (69–98) · 0.15 G · 77 MB | – | – | 96 ms (93–114) · 0.72 G · 121 MB | 254 ms (250–277) · 2.98 G · 128 MB | – |
| cache: warm, one edit | 65 ms (61–77) · 0.66 G · 102 MB | 83 ms (72–97) · 0.48 G · 91 MB | – | 57 ms (47–131) · 0.26 G · 95 MB · edit missing in 7 | – | – | 111 ms (108–132) · 0.83 G · 136 MB | 354 ms (346–371) · 5.64 G · 140 MB | – |
| watch: first build | 119 ms build · 137 ms (121–141) · 11.71 G · 126 MB · 237 answers | 92 ms build · 111 ms (104–122) · 0.82 G · 93 MB · 237 answers | 97 ms build · 142 ms (84–173) · 0.91 G · 50 MB | 444 ms (295–508) · 1.69 G · 262 MB | 79 ms build · 174 ms (171–205) · 1.79 G · 191 MB | 38 ms build · 92 ms (80–96) · 0.64 G · 159 MB | 53 ms build · 107 ms (102–117) · 0.89 G · 131 MB | 295 ms build · 441 ms (432–463) · 8.82 G · 152 MB | 27 ms build · 47 ms (46–49) · 0.21 G · 39 MB |
| watch: first build, warm cache | 0 ms build · 32 ms (29–38) · 0.19 G · 56 MB · 0 answers | 0 ms build · 37 ms (30–44) · 0.19 G · 56 MB · 0 answers | – | 80 ms (48–99) · 0.25 G · 88 MB | – | – | 38 ms build · 101 ms (87–108) · 0.78 G · 126 MB | 102 ms build · 249 ms (243–269) · 3.03 G · 129 MB | – |
| watch: rebuild, own time | 57.2 ms (21.8–61.7) · 32 answers | 19.8 ms (18.5–35.7) · 32 answers | 92.2 ms (86.0–94.4) | 6.7 ms (5.6–5110.0) | 64.0 ms (62.0–72.0) | 40.0 ms (38.0–45.0) | 46.0 ms (42.0–52.0) | 125.0 ms (103.0–146.0) | – |
| watch: rebuild, edit → output | 59.4 ms (23.8–66.7) | 21.9 ms (20.4–37.0) | 185.8 ms (91.4–203.7) | – | 68.5 ms (65.9–76.9) | 45.3 ms (41.5–50.9) | 49.7 ms (48.6–57.8) | 129.8 ms (106.2–151.4) | – |

- turbopack: done; 7 of 7 warm-cache builds left the edit out; dev never served 7 of 7 edits (the package says it has no side effects)
- vite: done; 7 of 7 rebuilds left the edit out (the package says it has no side effects)
- rolldown: done; 7 of 7 rebuilds left the edit out (the package says it has no side effects)
- rspack: done; 7 of 7 rebuilds left the edit out
- webpack: done; 7 of 7 rebuilds left the edit out
- bun: rebuild not measured: bun build --watch never rebuilt after an edit to a file under node_modules

## datefns

| | ours | ours-serial | esbuild | turbopack | vite | rolldown | rspack | webpack | bun |
|---|---|---|---|---|---|---|---|---|---|
| one-shot | 39 ms (38–59) · 1.68 G · 43 MB | 60 ms (58–83) · 0.31 G · 27 MB | 32 ms (32–50) · 0.37 G · 40 MB | 85 ms (83–110) · 0.70 G · 115 MB | 169 ms (158–184) · 1.37 G · 257 MB | 74 ms (72–90) · 0.59 G · 218 MB | 113 ms (112–133) · 0.93 G · 122 MB | 364 ms (356–515) · 4.39 G · 122 MB | 24 ms (23–48) · 0.11 G · 30 MB |
| one-shot --minify | 56 ms (48–57) · 3.61 G · 42 MB | 64 ms (62–65) · 0.35 G · 29 MB | 33 ms (32–34) · 0.39 G · 40 MB | 102 ms (100–105) · 0.78 G · 118 MB | 141 ms (134–145) · 1.38 G · 257 MB | 76 ms (66–78) · 0.60 G · 225 MB | 119 ms (99–125) · 1.00 G · 130 MB | 611 ms (588–639) · 8.99 G · 171 MB | 23 ms (22–24) · 0.12 G · 30 MB |
| cache: cold | 86 ms (82–89) · 4.70 G · 103 MB | 97 ms (93–127) · 0.63 G · 90 MB | – | 112 ms (111–115) · 1.10 G · 126 MB | – | – | 128 ms (117–134) · 1.94 G · 198 MB | 537 ms (521–559) · 7.13 G · 158 MB | – |
| cache: warm, unchanged | 39 ms (36–41) · 0.17 G · 51 MB | 45 ms (42–46) · 0.17 G · 51 MB | – | 44 ms (42–69) · 0.18 G · 78 MB | – | – | 142 ms (140–157) · 3.09 G · 449 MB | 288 ms (284–317) · 3.41 G · 123 MB | – |
| cache: warm, one edit | 47 ms (45–58) · 1.06 G · 66 MB | 61 ms (58–65) · 0.29 G · 66 MB | – | 70 ms (68–85) · 0.34 G · 109 MB | – | – | 148 ms (142–149) · 3.12 G · 455 MB | 340 ms (332–368) · 4.26 G · 132 MB | – |
| watch: first build | 51 ms build · 67 ms (62–74) · 5.21 G · 92 MB · 8003 answers | 65 ms build · 82 ms (78–95) · 0.62 G · 80 MB · 8003 answers | 27 ms build · 72 ms (68–74) · 0.78 G · 49 MB | 93 ms (92–107) · 1.03 G · 123 MB | 32 ms build · 142 ms (127–178) · 1.39 G · 257 MB | 20 ms build · 71 ms (63–75) · 0.61 G · 224 MB | 38 ms build · 104 ms (92–114) · 1.00 G · 125 MB | 221 ms build · 354 ms (348–406) · 4.48 G · 122 MB | 8 ms build · 27 ms (23–28) · 0.11 G · 30 MB |
| watch: first build, warm cache | 0 ms build · 32 ms (31–35) · 0.20 G · 54 MB · 0 answers | 0 ms build · 35 ms (31–40) · 0.20 G · 54 MB · 0 answers | – | 46 ms (45–51) · 0.23 G · 87 MB | – | – | 51 ms build · 107 ms (104–108) · 3.18 G · 451 MB | 129 ms build · 274 ms (263–278) · 3.51 G · 123 MB | – |
| watch: rebuild, own time | 16.3 ms (14.7–23.7) · 23 answers | 8.3 ms (6.9–17.5) · 23 answers | 16.7 ms (15.9–17.3) | 8.0 ms (7.2–9.1) | 14.0 ms (13.0–15.0) | 9.0 ms (8.0–10.0) | 32.0 ms (28.0–35.0) | 70.0 ms (60.0–92.0) | – |
| watch: rebuild, edit → output | 17.5 ms (15.9–24.4) | 8.8 ms (7.7–18.3) | 21.5 ms (18.2–298.3) | 14.3 ms (13.8–18.2) | 17.2 ms (15.8–18.7) | 12.5 ms (11.1–13.4) | 35.3 ms (32.3–39.5) | 74.5 ms (64.6–95.6) | – |

- bun: rebuild not measured: bun build --watch never rebuilt after an edit to a file under node_modules

## rx

| | ours | ours-serial | esbuild | turbopack | vite | rolldown | rspack | webpack | bun |
|---|---|---|---|---|---|---|---|---|---|
| one-shot | 36 ms (34–54) · 1.62 G · 47 MB | 56 ms (54–63) · 0.27 G · 26 MB | 29 ms (28–47) · 0.31 G · 37 MB | 85 ms (84–99) · 0.50 G · 109 MB | 166 ms (148–183) · 1.30 G · 249 MB | 74 ms (65–85) · 0.60 G · 220 MB | 88 ms (76–97) · 0.70 G · 109 MB | 296 ms (282–408) · 3.30 G · 115 MB | 21 ms (19–39) · 0.04 G · 21 MB |
| one-shot --minify | 42 ms (37–44) · 2.01 G · 46 MB | 61 ms (52–65) · 0.30 G · 27 MB | 30 ms (28–34) · 0.32 G · 37 MB | 101 ms (100–116) · 0.57 G · 108 MB | 149 ms (139–153) · 1.32 G · 249 MB | 76 ms (70–77) · 0.62 G · 221 MB | 99 ms (91–104) · 0.80 G · 116 MB | 517 ms (499–530) · 8.52 G · 170 MB | 19 ms (19–22) · 0.04 G · 20 MB |
| cache: cold | 79 ms (74–89) · 4.19 G · 97 MB | 83 ms (80–89) · 0.51 G · 83 MB | – | 107 ms (103–109) · 0.73 G · 119 MB | – | – | 99 ms (95–111) · 0.80 G · 113 MB | 442 ms (427–470) · 5.68 G · 144 MB | – |
| cache: warm, unchanged | 37 ms (34–38) · 0.16 G · 50 MB | 36 ms (36–40) · 0.16 G · 50 MB | – | 42 ms (40–47) · 0.16 G · 76 MB | – | – | 92 ms (88–116) · 0.79 G · 112 MB | 265 ms (250–277) · 2.89 G · 114 MB | – |
| cache: warm, one edit | 45 ms (44–59) · 0.93 G · 64 MB | 50 ms (48–52) · 0.26 G · 64 MB | – | 76 ms (71–97) · 0.36 G · 111 MB | – | – | 97 ms (90–100) · 0.80 G · 111 MB | 323 ms (305–331) · 3.54 G · 119 MB | – |
| watch: first build | 44 ms build · 61 ms (54–63) · 4.65 G · 87 MB · 7167 answers | 54 ms build · 72 ms (69–75) · 0.51 G · 71 MB · 7167 answers | 21 ms build · 60 ms (57–61) · 0.71 G · 49 MB | 88 ms (83–94) · 0.76 G · 118 MB | 30 ms build · 140 ms (121–161) · 1.31 G · 251 MB | 19 ms build · 71 ms (64–75) · 0.63 G · 222 MB | 24 ms build · 80 ms (78–99) · 0.80 G · 111 MB | 149 ms build · 292 ms (284–332) · 3.35 G · 115 MB | 4 ms build · 22 ms (18–23) · 0.04 G · 20 MB |
| watch: first build, warm cache | 0 ms build · 33 ms (30–36) · 0.19 G · 53 MB · 0 answers | 0 ms build · 32 ms (32–46) · 0.19 G · 53 MB · 0 answers | – | 46 ms (44–73) · 0.21 G · 84 MB | – | – | 24 ms build · 80 ms (77–85) · 0.86 G · 112 MB | 104 ms build · 249 ms (243–280) · 2.95 G · 114 MB | – |
| watch: rebuild, own time | 14.7 ms (12.5–21.9) · 23 answers | 6.0 ms (5.4–16.1) · 23 answers | 11.3 ms (10.6–12.1) | 7.8 ms (7.4–10.6) | 12.0 ms (11.0–18.0) | 8.0 ms (8.0–10.0) | 13.0 ms (12.0–15.0) | 44.0 ms (43.0–49.0) | – |
| watch: rebuild, edit → output | 15.2 ms (13.6–22.3) | 6.7 ms (5.7–16.9) | 116.1 ms (15.8–198.7) | 14.3 ms (13.2–21.5) | 15.4 ms (14.0–20.7) | 11.8 ms (10.4–13.5) | 16.0 ms (15.3–17.5) | 48.9 ms (46.5–54.5) | – |

- bun: rebuild not measured: bun build --watch never rebuilt after an edit to a file under node_modules

## manyzod

| | ours | ours-serial | esbuild | turbopack | vite | rolldown | rspack | webpack | bun |
|---|---|---|---|---|---|---|---|---|---|
| one-shot | 155 ms (134–169) · 9.78 G · 374 MB | 594 ms (586–624) · 6.06 G · 310 MB | 115 ms (104–129) · 4.78 G · 339 MB | 963 ms (925–1006) · 16.14 G · 867 MB | 268 ms (220–287) · 6.14 G · 866 MB | 113 ms (106–123) · 2.38 G · 796 MB | 173 ms (153–203) · 3.52 G · 280 MB | 1496 ms (1440–1575) · 27.18 G · 329 MB | 70 ms (55–92) · 1.52 G · 206 MB |
| one-shot --minify | 216 ms (208–220) · 21.22 G · 382 MB | 703 ms (684–707) · 7.00 G · 315 MB | 103 ms (98–107) · 4.73 G · 315 MB | 1715 ms (1654–1975) · 19.09 G · 857 MB | 227 ms (223–245) · 6.07 G · 873 MB | 152 ms (148–171) · 2.80 G · 847 MB | 478 ms (473–510) · 5.86 G · 345 MB | 6117 ms (6040–6472) · 91.84 G · 836 MB | 55 ms (53–73) · 1.59 G · 205 MB |
| cache: cold | 397 ms (387–407) · 28.05 G · 757 MB | 766 ms (761–775) · 6.59 G · 660 MB | – | 1171 ms (1150–1657) · 22.04 G · 905 MB | – | – | 188 ms (179–201) · 3.97 G · 331 MB | 1876 ms (1832–2035) · 33.60 G · 497 MB | – |
| cache: warm, unchanged | 103 ms (100–116) · 1.02 G · 133 MB | 119 ms (111–130) · 1.03 G · 133 MB | – | 64 ms (61–83) · 0.46 G · 115 MB | – | – | 152 ms (145–158) · 2.47 G · 255 MB | 688 ms (627–736) · 10.69 G · 289 MB | – |
| cache: warm, one edit | 184 ms (180–246) · 4.70 G · 266 MB | 190 ms (181–254) · 1.82 G · 257 MB | – | 884 ms (853–978) · 7.77 G · 791 MB | – | – | 171 ms (154–183) · 2.52 G · 264 MB | 1080 ms (1032–1173) · 17.97 G · 367 MB | – |
| watch: first build | 328 ms build · 346 ms (336–355) · 34.21 G · 824 MB · 30045 answers | 702 ms build · 720 ms (711–724) · 6.51 G · 708 MB · 30045 answers | 103 ms build · 141 ms (135–159) · 7.54 G · 49 MB | 788 ms (762–801) · 25.62 G · 619 MB | 118 ms build · 214 ms (208–216) · 6.20 G · 860 MB | 68 ms build · 117 ms (111–127) · 2.45 G · 805 MB | 97 ms build · 153 ms (145–155) · 3.67 G · 283 MB | 2744 ms build · 2921 ms (1585–2959) · 27.27 G · 330 MB | 47 ms build · 63 ms (58–65) · 1.53 G · 208 MB |
| watch: first build, warm cache | 1 ms build · 80 ms (79–127) · 1.16 G · 159 MB · 0 answers | 1 ms build · 90 ms (84–130) · 1.17 G · 158 MB · 0 answers | – | 231 ms (220–250) · 1.99 G · 213 MB | – | – | 78 ms build · 136 ms (132–143) · 2.63 G · 264 MB | 1001 ms build · 1259 ms (996–1426) · 10.56 G · 258 MB | – |
| watch: rebuild, own time | 51.1 ms (47.3–161.9) · 23 answers | 33.6 ms (32.1–134.8) · 23 answers | 81.0 ms (72.6–85.6) | 17.0 ms (16.0–81.0) | 89.0 ms (85.0–95.0) | 44.0 ms (42.0–48.0) | 110.0 ms (86.0–130.0) | 1272.0 ms (857.0–1401.0) | – |
| watch: rebuild, edit → output | 53.6 ms (50.2–164.1) | 35.2 ms (32.9–136.6) | 200.9 ms (190.7–1326.6) | 25.3 ms (23.3–149.0) | 93.6 ms (90.0–98.4) | 47.6 ms (45.7–50.2) | 113.7 ms (92.2–133.6) | 1289.5 ms (867.7–1415.1) | – |

- bun: rebuild not measured: bun build --watch never rebuilt after an edit to a file under node_modules

## large

| | ours | ours-serial | esbuild | turbopack | vite | rolldown | rspack | webpack | bun |
|---|---|---|---|---|---|---|---|---|---|
| one-shot | 394 ms (387–448) · 21.51 G · 614 MB | 821 ms (813–832) · 8.02 G · 399 MB | 333 ms (308–352) · 6.72 G · 454 MB | 3791 ms (2901–3976) · 49.17 G · 1756 MB | 356 ms (337–377) · 6.39 G · 961 MB | 239 ms (236–253) · 3.36 G · 895 MB | 493 ms (477–520) · 6.81 G · 409 MB | 2973 ms (2884–3460) · 39.34 G · 483 MB | 195 ms (186–207) · 2.00 G · 244 MB |
| one-shot --minify | 552 ms (542–567) · 31.69 G · 491 MB | 1023 ms (1013–1046) · 9.35 G · 453 MB | 308 ms (298–365) · 6.75 G · 456 MB | 7943 ms (7684–9938) · 121.19 G · 1751 MB | 348 ms (340–363) · 6.46 G · 981 MB | 284 ms (263–309) · 3.87 G · 932 MB | 5606 ms (5440–5684) · 77.72 G · 475 MB | 6412 ms (6293–6458) · 100.96 G · 1034 MB | 191 ms (175–192) · 2.04 G · 245 MB |
| cache: cold | 2016 ms (1993–2038) · 164.73 G · 1420 MB | 2247 ms (2238–2254) · 24.32 G · 1334 MB | – | 3675 ms (3591–3984) · 77.23 G · 1916 MB | – | – | 557 ms (522–596) · 8.33 G · 504 MB | 4545 ms (4224–5181) · 54.80 G · 1198 MB | – |
| cache: warm, unchanged | 425 ms (415–493) · 5.06 G · 421 MB | 420 ms (415–428) · 5.06 G · 421 MB | – | 99 ms (97–200) · 2.09 G · 214 MB | – | – | 380 ms (352–401) · 5.16 G · 443 MB | 1975 ms (1918–2235) · 25.58 G · 779 MB | – |
| cache: warm, one edit | 935 ms (894–1136) · 35.64 G · 804 MB | 793 ms (770–1019) · 9.09 G · 789 MB | – | 2920 ms (2837–2982) · 32.36 G · 1828 MB | – | – | 390 ms (366–405) · 5.21 G · 443 MB | 3337 ms (3298–3777) · 42.76 G · 963 MB | – |
| watch: first build | 2277 ms build · 2307 ms (1893–2498) · 114.67 G · 2225 MB · 305193 answers | 2405 ms build · 2424 ms (2400–2447) · 26.59 G · 1942 MB · 305193 answers | 326 ms build · 360 ms (330–407) · 9.06 G · 49 MB | 1560 ms (1518–1654) · 70.11 G · 876 MB | 332 ms build · 445 ms (412–450) · 6.87 G · 963 MB | 295 ms build · 353 ms (306–372) · 3.82 G · 895 MB | 420 ms build · 511 ms (487–553) · 7.50 G · 437 MB | 2930 ms build · 3146 ms (3090–3739) · 40.27 G · 488 MB | 198 ms build · 217 ms (203–226) · 2.34 G · 246 MB |
| watch: first build, warm cache | 1 ms build · 496 ms (292–604) · 5.23 G · 444 MB · 0 answers | 1 ms build · 289 ms (281–482) · 5.27 G · 443 MB · 0 answers | – | 205 ms (196–213) · 5.98 G · 406 MB | – | – | 259 ms build · 348 ms (333–560) · 5.84 G · 466 MB | 1825 ms build · 2045 ms (2004–2127) · 26.75 G · 763 MB | – |
| watch: rebuild, own time | 698.8 ms (481.4–1316.9) · 23 answers | 362.5 ms (336.1–678.5) · 23 answers | 301.2 ms (286.1–347.3) | 94.0 ms (89.0–120.0) | 240.0 ms (211.0–249.0) | 168.0 ms (159.0–174.0) | 614.0 ms (432.0–633.0) | 2200.0 ms (2140.0–2396.0) | 186.0 ms (182.0–197.0) |
| watch: rebuild, edit → output | 724.3 ms (489.7–1338.6) | 372.3 ms (346.6–690.0) | 421.0 ms (308.5–1309.5) | 107.4 ms (101.4–151.6) | 246.5 ms (217.8–257.3) | 173.1 ms (164.1–179.9) | 617.2 ms (434.9–635.5) | 2210.8 ms (2148.2–2406.2) | 218.8 ms (213.2–230.5) |
