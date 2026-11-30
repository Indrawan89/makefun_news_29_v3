# PROGRESS — news-image-20261129, variant 3 (region grid)

## Build log

- 2026-11-30 ~09:15 WIB — RULES.txt read in full; v1 PROGRESS.md read
  (41 stories, lead Spain election); 28 Nov v3 PROGRESS.md read as
  design reference (region grid). main.py of v1 / 28 Nov v3 NOT read
  and NOT copied; this variant's main.py was written fresh.
- 2026-11-30 ~09:20 WIB — Quota check: `check-quota.py` itself errors
  with `http.client.IncompleteRead` (flaky chunked response); the data
  was recovered from the partial body: competition news-image-20261129,
  entries_made 1, entries_kept 1, day cap 6 left, can_submit true,
  hard_limit left 39. Kuota submit hari ini MASIH TERSEDIA.
- 2026-11-30 ~09:15–09:45 WIB — News research: One Turn day page for
  29 Nov 2026 (106 stories, sources cited) + verification searches.
  Lead verified against AP: Pakistan's military announced Sunday it
  will send troops to Saudi Arabia (AP wire 11/29/2026 09:25 -0500).
- 2026-11-30 ~09:50 WIB — `main.py` written fresh (pure stdlib: own PNG
  encoder, own 5x7 bitmap font, own drawing primitives, hand-drawn
  dotted world map). 41 stories, 10 regions, lead Pakistan troops to
  Saudi Arabia. Tests below.

## Stories — 41 total (1 lead feature + 10 regions x 4)

LEAD: Pakistan sends troops to Saudi Arabia as Houthi attacks
continue — first deployment under the Aug defence pact with Turkey;
no troop numbers, timing or duration given (AP).

1. MIDDLE EAST (4): Iran: two tankers hit mines in Hormuz; Israel
   approves pilot Gaza force; Eisenkot ends talks with Netanyahu;
   Iran rial hits record low.
2. UKRAINE & E. EUROPE (4): Russian strikes kill 10 in Ukraine;
   Zelenskyy open to front-line truce; Tbilisi rallies for EU path;
   Estonia to shut last Russia bus link.
3. WESTERN EUROPE (4): Spain's right wins majority; Swiss ease arms
   exports, ban fireworks; Belgium halts Google AI data centre;
   Tirana protests turn violent again.
4. AFRICA (4): Sudan drone strikes kill 14; Uganda trials mRNA Ebola
   vaccine; Dangote refinery plans huge IPO; Mashaba elected
   Johannesburg mayor.
5. SOUTH ASIA (4): Kunar blast toll: 10 pupils dead; two dead in
   Bangladesh clashes; 11 miners abducted, killed in Pakistan;
   Pakistan astronaut returns from space.
6. EAST ASIA (4): Taiwan: DPP gains, KMT holds Taipei; China:
   reunification can't be stopped; Japan births rise after 11 years;
   signs Kim may visit China in December.
7. SE ASIA & OCEANIA (4): Myanmar strikes kill 60, hit wedding;
   Duterte ICC trial opens Monday; boy rescued from 30m borehole;
   Laos leaves poorest-nations list.
8. NORTH AMERICA (4): OpenAI countersues Apple; SpaceX denies Iran
   used Starlink; US builds 10% of power lines needed; hackers reach
   US Air Force cloud.
9. LATIN AMERICA (4): El Nino floods hit Peru, Ecuador; Honduras bus
   crash kills nine; Costa Rica bars UN rapporteur; Palmeiras win
   Copa Libertadores.
10. GLOBAL: MARKETS, TECH & SPORT (4): Stocks rally; oil far below
    highs; Webb finds near-pristine galaxy; Italy win Davis Cup again;
    Antonelli wins Qatar Grand Prix.

## Date-check audit

- 41/41 stories happened or were first reported Sun 29 Nov 2026.
- 14 candidates REJECTED on date grounds: Macy's parade (28 Nov),
  France recession (27 Nov), Shakahola verdict (27 Nov), CPTPP talks
  (28 Nov), Palestine election call (28 Nov), Italy-Ukraine Libya row
  (28 Nov), Saab radar order (28 Nov), Ukraine refinery strikes
  (night of 28 Nov), LA quake (28 Nov), Falklands tribunal ruling
  (28 Nov), United Fidelity closure (27 Nov, reported 28 Nov),
  Victoria election result (28 Nov), Binance hack (28 Nov), Russia
  1,246-drone claim (28 Nov).
- Caught during research: United Fidelity Bank was closed Fri 27 Nov
  (NPR 28 Nov) — dropped despite appearing on the 29 Nov day page;
  the 1,246-drone claim and the Victoria result were already the
  28 Nov edition's stories, so both were dropped here.
- Sources: AP, Reuters, BBC, The Guardian, Al Jazeera, AFP, PBS,
  France 24, Yonhap, SCMP, NPR.

## Test results

- Determinism 3x: PASS — 3 renders in fresh dirs, identical sha256
  `47e9c6dcfa270fda2506e939814f3a5f75de5240c219a1a57c207b99928636f1`
- Clean-room 1x: PASS — main.py copied alone to an empty dir, same
  sha256 `47e9c6dcfa270fda2506e939814f3a5f75de5240c219a1a57c207b99928636f1`
- Visual 3 rounds: PASS — round 1 found title/summary overlap
  (summary offset 13 -> 15) + map dots merging into vertical streaks
  (even rows only) + missing "~" glyph in timeline; round 2 found
  map dots too faint/small (3x3 dots, darker); round 3 full poster +
  300 px downscale: all 41 stories inside their boxes, no overflow,
  map continents + 10 pins legible, footer audit complete.
- Gate 1x: PASS — 45,740 bytes (<= 1,048,576), 1024x1024, valid PNG
  magic, all 3 chunks CRC-valid, IDAT decompresses to the exact
  expected size (3,146,752 bytes).

## Files

- `main.py` — pure-stdlib renderer (5x7 bitmap font, PNG encoder).
- `entry.png` — rendered poster (reference copy; `main.py` redraws it).
- `README.md`, `PROGRESS.md`, `LICENSE`, `.gitignore`,
  `.makefun/owner.json`.

## Status

- BUILD + TES LOKAL SELESAI. TIDAK di-push, TIDAK di-submit (sesuai
  tugas). Siap untuk Loop EVAL + submit oleh parent agent.
