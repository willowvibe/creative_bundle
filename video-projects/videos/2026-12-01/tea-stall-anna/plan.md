# Tea stall anna: plan (DeveeKitchen long, first video under the spoken-Telugu + conversation-hook rules)

Status: **angle changed 2026-12-02** to "where does ₹15 go" (owner pick after the competitor check, `notes.md`); the outline below is the original plan, the live script is `script.md`. Original status: plan (2026-12-01). Nothing bought. Built from the 2:40 pilot
`videos/2026-11-12/chai-stall-breakdown/` (16:9, 11 scenes, never published, another voice).

## What changes vs the pilot

| | Pilot (12 Nov) | This video |
|---|---|---|
| Voice of the script | Documentary narrator ("రోడ్డు పక్క టీ బండి ఓనర్‌కి…", "సూర్యుడు రాకముందే") | Spoken Hyderabad Telugu with the English words people say (profit, monthly, rent, cost, sale) |
| Frame | An abstract stall | **One anna outside "my office"**: hook, a mid-video return, the close |
| Length | 2:40 | **3:40–4:00** (≈ 320–350 Telugu words at ~88/min), every new scene moves the answer |
| Answer | ₹2,432/day × 30 = ₹72,960 | The same day maths, then the **real month** (Sundays/rain) and **his own hours**: the honest answer |
| Numbers | 12 Nov prices, maths by hand | `tally.py` + tests, prices refreshed to the build date, అంచనా on screen |
| Voice | `EohubqvAiTiSkWCp1vu7` | The owner's clone `ATYMJR0SnaN1mSrsnZEi`, `eleven_v4` |

## Scene outline (target ≈ 3:50)

| # | Scene | s | What it says (spoken style, final words come at gate 3) | Visual |
|---|---|---|---|---|
| 1 | Hook: the anna | 12 | "రోజూ మా ఆఫీస్ బయట ఒక టీ అన్నని చూస్తుంటా, full busy. అసలు ఆ అన్నకి monthly ఎంత profit వస్తుంది?" | 10 s of stock video, a tea stall in a rush; hook beats |
| 2 | Honest setup + rush hours | 18 | "ఒక average stall అనుకుందాం": ₹15 cup, 400 cups; who buys them (8–11 AM office/college, 4–7 PM break) | stock + `big_stat` 400 |
| 3 | 5 AM milk | 18 | 24 L × ₹62 = ₹1,488 "ఇంకా జనం లేవకముందే" | stock milk boiling + calc |
| 4 | Tea powder + sugar | 14 | ₹180 + ₹144 | calc |
| 5 | Gas | 14 | commercial cylinder ÷ 5 days | calc |
| 6 | Cups → cost per cup | 16 | ₹240; "ఒక్కో కప్పుకి పడే cost ₹6.67" | `big_stat` |
| 7 | Helper + spot rent | 20 | ₹600 + ₹300; one line on why he pays rent for a footpath spot (the crowd at the gate) | calc; tally −₹3,568 |
| 8 | **Mid return + break-even** | 20 | "పొద్దున్నే అన్న ₹3,568 minus… మరి ఎన్ని కప్పులు అమ్మితే zero?": the break-even cup count from `tally.py` (≈ 154, not 238: milk/tea/sugar/cups are per-cup costs) | `progress`/counter |
| 9 | Sales | 14 | 400 × ₹15 = ₹6,000 → +₹2,432 | tally |
| 10 | Twist: milk | 18 | 42% of cost is milk; ₹2 a litre more = ₹1,440 a month; "అందుకే పాల rate పెరిగితే చాయ్ rate పెంచేస్తారు" | `big_stat` 42% |
| 11 | **The real month** | 22 | Sundays/holidays/rain → ~25–26 full days, not 30 → the real monthly figure | waterfall or calc |
| 12 | **His own hours** | 22 | 5 AM–9 PM ≈ 15–16 h a day; per hour vs a salaried job; no lecture, the maths speaks | `bar_compare` |
| 13 | Close: back to the anna | 15 | "ఇది మన అంచనా. ఆ అన్నకి monthly దాదాపు ₹__ మిగలొచ్చు, కానీ రోజంతా కష్టం తనదే. మీ ఏరియాలో కప్పు చాయ్ ఎంత?" + next video | stock video + end card |

agy's ranked add-ons used: 1 (real month), 2 (own hours), 3 (break-even), 4 (rush hours), and 5 folded into
scene 7 as one line. 6 (wastage) dropped: it makes the video longer without changing the answer.

## Style rules for this script (from agy; Sarvam's rewrite barely changed the text)

- English nouns people say: profit, monthly, daily, rent, cost, sale, total, minus, helper salary, spot.
- Active verbs: "400 కప్పులు అమ్ముతాడు / sale అవుతాయి", not "అమ్ముడవుతాయి".
- పొద్దున్నే, not తెల్లవారుజాము. "divide చేస్తే" / "కప్పుకి చూసుకుంటే", not "పంచితే".
- Spoken endings where natural: పోతది/అయిపోద్ది, మిగలొచ్చు. Connectors in moderation: మరి, అసలు, కదా, చూడండి.
- Avoid: "ఎప్పుడైనా ఆలోచించారా", గైస్/బ్రో/సో/అన్నమాట spam, heavy Telangana slang (గిట్ల, మస్తు) mixed with coastal
  markers. One register: neutral Hyderabad.
- Honesty: "అనుకుందాం / మన అంచనా / మిగలొచ్చు", never "అన్నకి ₹72,960 వస్తుంది" as fact.
- TTS: test that ElevenLabs reads the inline English words (continuous, profit, monthly) cleanly on a 1-line sample
  before the full buy; put any problem word in `pronunciations:`.

## Charts: plain, with icons (owner rule, 2026-12-01)

No line charts. Every cost and actor gets its icon, and every chart says one thing:

| Scene | Chart | Icons |
|---|---|---|
| 2 | `array` row of tea glasses (1 glass = 20 cups) → 400 | tea glass |
| 3–7 | calc rows, each with its icon | milk packet, tea leaf, sugar, **gas cylinder**, paper cup, helper, shop |
| 8 | break-even counter: glasses fill up to the zero line | tea glass, rupee |
| 10 | `waffle` 100 squares, 42 of them milk | milk |
| 11 | calendar strip: 30 days with Sundays/rain days greyed out | calendar, rain cloud |
| 12 | two icon bars: anna per hour vs an office job per hour | clock, tea stall, office bag |

**Engine work first (video-editor, delegated):**
- Vendor the missing Lucide icons (milk, coffee/cup, bike, calendar, cloud-rain, indian-rupee, wallet, briefcase,
  truck) and draw custom SVGs where Lucide has none: an LPG cylinder, a delivery rider on a scooter, a tea glass,
  a chai kettle (simple line style that matches Lucide, ISC-compatible originals).
- Accept `icon:` on calc rows, waterfall steps, ledger rows and sequence steps (today only `big_stat` and
  `bar_compare` take it), plus a test render each. The Swiggy and tiffin videos can use the same icons later.

## Order of work (the skill's gated path)

1. **Gate 1, topic:** trend scan + **Telugu competitor check** ("tea stall business profit telugu", last 90 days).
   Many Telugu chai-income videos exist, so our angle must differ: the one anna + break-even cup + his own hours.
2. **Gate 2, numbers:** `tally.py` + tests (day, break-even, real month, per hour, ₹2 milk what-if); refresh LPG,
   milk, sugar and tea powder prices to the build date and date every source.
3. **Gate 3, script:** written spoken-first. Sarvam's check is tightened to flag *formal* lines, not only bookish
   ones (`narration_check.py --style spoken`, a small engine change), then agy, then `chart_check.py`.
4. **Gate 4, screen plan:** stock video for every present-day shot (pilot clips reused where they fit).
5. **Gate 5, owner read aloud.** 6 build (voice ~$0.10, music) → 7 agy per render + owner watch → 8 package.

## Owner decisions (2026-12-01)

- **Slot:** Sun **3 Jan 2027** 18:00 IST (keeps the 2-money-videos-a-month cap).
- **Anna:** an imagined "average" anna ("అనుకుందాం"), numbers are our అంచనా.
- **Andhra Short v10:** rewrite it under the spoken-Telugu rule before its voice is bought (done first).
