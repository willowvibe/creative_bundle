# DeveeKitchen — channel kit

**Channel:** [@deveekitchen](https://www.youtube.com/@deveekitchen) · `UC4-LIpaZur7StCh76r62J5Q` ·
148K subscribers · 574 videos · 43.7M lifetime views (public API, 2026-11-30)
**Direction:** "food, explained" in Telugu — food-business teardowns, district food maps, how-it's-made.
Strategy and rules: `docs/superpowers/specs/2026-11-14-deveekitchen-first-3-videos-design.md` (Rev 4);
slate evidence: `docs/research/2026-11-26-deveekitchen-trend-scan.md`.

This file is the source of truth for what the live channel page should say. Change it here first, then
in Studio, and note the date in the change log at the bottom.

---

## 1. Live state before the pivot (2026-11-30)

| Field | Live value | Problem |
|---|---|---|
| Name / handle | Devee Kitchen / `@deveekitchen` | Fine — keep (subscribers know it) |
| About | "Welcome to Devee Kitchen, where every dish tells a story… recipes, travel vlogs…" (English, ~900 chars) | Describes the old recipe/vlog channel; no Telugu; no promise of what's next |
| Keywords | indian recipe, cooking tips, fusion food, vegan, baking… (19, English) | All recipe terms; none match the new formats or Telugu search |
| Channel trailer | `cJT1fPLQoAw` (old) | Sells the old format to new visitors |
| Default language | not set | Telugu captions/metadata don't get language credit |
| Playlists | 50, incl. duplicates (`Food Facts` ×2, `cleaning` ×2, `travel` ×2, `Cakes` ×2) and off-topic (`German stories`, `Funny animals`, `Hair Oil`, `devotional`, `Pooja vidhanam`) | No home for the new videos; cluttered home tab |
| Recent uploads | Shorts/reels, mixed topics (devotional, recipes, "what I ate") | Audience mismatch the spec diagnosed |
| Links | Patreon | Keep |

## 2. New channel page — exact text

### 2.1 Description (About)

Telugu first (the first ~120 characters show in search and on the channel header), English after.

```text
మనం రోజూ తినే ఫుడ్ వెనుక ఉన్న లెక్కలు, కథలు — తెలుగులో.

ఫుడ్ హిస్టరీ, ఫుడ్ ఎకనామిక్స్, వంటల వెనుక సైన్స్ — సింపుల్ గ్రాఫిక్స్‌తో వివరంగా.
ప్రతి సంఖ్యకి సోర్స్ ఉంటుంది, అంచనాలని అంచనాలుగానే చెబుతాం.

2018 నుంచి చేసిన 500+ వంటల వీడియోలు ఇక్కడే ఉన్నాయి — ప్లేలిస్ట్‌లలో చూడండి.

Devee Kitchen — food, explained in Telugu.
Food history, food economics and recipes explained: the money, the past and the making behind
everyday food. Every number is sourced and estimates are labelled. Narration uses
an AI voice of the channel owner; AI-assisted visuals are disclosed in each video.
Our recipe videos from 2018 onward are still here in the playlists.

Support the channel: https://www.patreon.com/deveekitchen
```

### 2.2 Keywords (Studio → Customization → Basic info is gone; set in Settings → Channel → Keywords)

```text
"devee kitchen" deveekitchen "food history" "food economics" "food explained" "recipes explained" "food facts" "food history telugu" "food economics telugu" "food business telugu" "telugu food" "telugu recipes" "south indian food" "indian food history" ఫుడ్ హిస్టరీ ఫుడ్ ఎకనామిక్స్ తెలుగు వంటలు
```

### 2.3 Channel settings

| Setting | Value |
|---|---|
| Country | India (already) |
| Default video language (Settings → Upload defaults) | Telugu |
| Channel default language (Basic info) | Telugu, with an English translation of name + description |
| Trailer for non-subscribers | **None until the tiffin video is public**, then the tiffin video |
| Featured video for returning subscribers | Latest upload (default) |
| Links | Patreon (keep) |
| Banner | `docs/channels/deveekitchen-banner.jpg` (2560×1440, text inside the 1546×423 safe area; illustrated AI background from PoYo nano-banana-2.1, source `deveekitchen-banner.html`; alternative `deveekitchen-banner-alt-market.jpg`) |
| Profile picture | Keep current (recognition for 148K existing subscribers) |

### 2.4 Playlists — new

Create **public** once the first video for each is public (an empty public playlist looks abandoned).

| Playlist | Description | First video |
|---|---|---|
| `ఫుడ్ వెనుక లెక్కలు \| Food, Explained` | మనం తినే ఫుడ్ వెనుక డబ్బు, చరిత్ర, తయారీ — సోర్సులతో. Food economics and history in Telugu. | Tiffin centre teardown |
| `ఏ జిల్లాకు ఏ ఫుడ్? \| District Food Map` | ఆంధ్ర, తెలంగాణ — ఒక్కో జిల్లాకు ఒక్కో రుచి. Every district's famous food, on the map. | Andhra Short |
| `ఎలా తయారవుతుంది? \| How It's Made` | మన ఫేమస్ స్వీట్లు, స్నాక్స్ ఎలా తయారవుతాయి — సంఖ్యలతో. | Pootharekulu / Tirupati laddu ep 1 (not made yet) |

Existing 50 playlists: per spec §8 the old catalogue is **not** deleted or re-titled. Optional tidy-up for the
owner only: merge the duplicate pairs and set the off-topic ones (`German stories`, `Funny animals`, `Hair
Oil`, `Unboxing`, `devotional`, `Pooja vidhanam`, `to learn`, `VSN`, `podcast`) to unlisted so the Home
tab shows food only.

### 2.5 Home tab layout (Customization → Layout)

1. For you (YouTube default) — off
2. **Shorts** — latest
3. `ఫుడ్ వెనుక లెక్కలు | Food, Explained`
4. `ఏ జిల్లాకు ఏ ఫుడ్? | District Food Map`
5. Popular videos (keeps the 2018 hits working for search visitors)
6. `Healthy recipes`, `Breakfast recipies`, `Snacks` (largest legacy playlists)

## 3. Upload defaults (Settings → Upload defaults)

| Field | Value |
|---|---|
| Visibility | Private (scheduled per video) |
| Category | Howto & Style (26) |
| Video language / title+description language | Telugu |
| Caption certification | None (not aired on TV) |
| Licence | Standard YouTube |
| Comments | On, "hold potentially inappropriate" |
| Tags (base, add per-video) | `deveekitchen, devee kitchen, telugu food, తెలుగు వంటలు, andhra food, telangana food` |
| Altered/synthetic content | Set **per video**: yes whenever AI voice or AI images appear (all new videos: the narration is AI) |

Default description (Upload defaults → Description), edited per video:

```text
{one-line Telugu claim}
{one-line English claim}

⏱️ Chapters
0:00 …

📊 Sources (dated)
- …

ℹ️ Estimates are labelled on screen. This is reporting, not business or financial advice.
Narration: AI voice (ElevenLabs) of the channel owner's own voice. {AI image disclosure if any}

#DeveeKitchen #TeluguFood
```

## 4. Formats and cadence

| Lane | Format | Length | Cadence | Rules |
|---|---|---|---|---|
| Food, Explained | Teardown / explainer, graphics + archive + stock | **3–5 min** (owner, 2026-11-30; the tiffin long is 8:22) | 1 every 10–14 days | Every number sourced and dated; estimates labelled; QA gates in spec §3 |
| District Food Map | Map Short, photo cards, zoom per district | 45–60 s | 1 per state, then regions | `video-editor/docs/MAP_SHORTS.md`; no burned captions; natural Telugu close |
| How It's Made | Process Short → long | 45–60 s / 8 min | after the map pair | Real numbers as calc cards; no AI factories |
| Cut-downs | Short from the strongest beat of each long | 45–60 s | 2–3 days after the long | Hook pass (`hook-writer` + vidIQ) first |

Publishing slot (Studio audience, last 28 days, read 2026-11-30: "most viewers" 7–8 PM IST every day, plus Sun 2–3 PM): long-form **Sunday 18:00 IST**; Shorts **18:30 IST** on weekdays.

**Visual hook (owner, 2026-11-30):** every long video opens with ≈10 s of real stock video (moving shots,
cut every ~3 s, no AI stills) under the hook text overlay: headline number in white, the question in the red
pill, yellow sub-line, the same words as the thumbnail. Shorts do the same in the first 2–3 s.

**Thumbnail:** illustrated PoYo background (subject left, plain dark right), Telugu text right-aligned in the
hook colours; two variants, owner picks. Template: `videos/2026-11-25/tiffin-centre-teardown/thumb/`.

All rules for building, packaging and uploading a DeveeKitchen video: skill `deveekitchen-video`
(`.claude/skills/deveekitchen-video/SKILL.md`).

Visual policy (Rev 4): no photoreal AI food or hands; AI food/people only as illustrated historical scenes,
labelled "AI చిత్రం" and disclosed. Never AI deities, idols or the Tirumala temple interior.

## 5. Pipeline — what's made, what's next

| # | Video | Folder | State (2026-12-02) | Blocking |
|---|---|---|---|---|
| 1 | టిఫిన్ సెంటర్ నిజంగా ఎంత సంపాదిస్తుంది? (long, 4:02 v6) | `videos/2026-11-25/tiffin-centre-teardown/` | **Scheduled** `-P7WiDK3RiE`, Sun 6 Dec 2026 18:00 IST (replaced the 8:22 `URoi5s_zDH4`, deleted 2026-12-01); question thumbnail, captions, end screen, ads on | Post + pin sources comment on 6 Dec; then set as trailer + featured video |
| 2 | ఆంధ్రలో ఏ జిల్లాకు ఏ ఫేమస్ ఫుడ్? (Short, 57.8 s) | `videos/2026-11-26/district-food-map/` | v10 final (Spice night palette, spoken Telugu); owner to upload with #4 | Owner upload (Studio drag) |
| 3 | Tiffin cut-down Short (hook: "రోజుకి ₹12,000 వస్తుంది… మిగిలేది ఎంత?") | — | Not started | #1 public |
| 4 | తెలంగాణలో ఏ జిల్లాకు ఏ ఫుడ్? (Short, 57.6 s) | `videos/2026-11-26/district-food-map/` | Final cut done 2026-12-02 (`tg-food-short.mp4`); `publish.yaml` not written yet | Owner upload with #2 |
| 5 | How It's Made ep 1 — pootharekulu (safer) or Tirupati laddu | — | Idea | Footage licence check |
| 6 | Air fryer: does it really use less oil? | — | Runner-up | — |
| 7 | హోటల్ vs Swiggy: ₹351 బిర్యానీలో ఎవరికి ఎక్కువ? (long, 5:16 v11) | `videos/2026-11-30/swiggy-biryani-order/` | **Scheduled** `GU13QeY3S2g`, Sun 20 Dec 2026 18:00 IST; paper cut-out thumbnail C | Re-check Studio copyright/ad checks before 20 Dec; post + pin sources comment after it is public |
| 8 | **Head-to-head Short:** tiffin owner vs biryani-hotel owner — ₹100లో ఎవరికి ఎక్కువ మిగులుతుంది? (Short, 45–60 s) | — (new folder when started) | **Planned for December** (owner, 2026-12-01). Reuse type: built only from #1 and #7 — both tested `tally.py` models, their pinned stock clips, charts and voice; new voice only for hook + bridge (~10–15 s) | Schedule after both longs are public: first weekday Shorts slot after 20 Dec (target Tue 22 Dec 18:30 IST, owner confirms). Links to both longs |
| 9 | మీ ₹15 చాయ్‌లో ఎవరికి ఎంత? (long, 4:06 v1) | `videos/2026-12-01/tea-stall-anna/` | v1 approved by the owner 2026-12-02; `publish.yaml` validated; thumbnail A picked | Upload + schedule Sun 3 Jan 2027 18:00 IST (Studio drag) |
| 10 | **New lane "90s వంటింటి కథలు", ep 1:** కరెంట్ పోయింది — 90s power-cut night, dinner on the roof (animated, **3:05**) | `videos/2026-12-03/karent-poyindi/` (pilot: `videos/2026-12-02/karent-poyindi-pilot/`) | **Final cut done 2026-12-03** (`karent-poyindi.mp4`, −14.6 LUFS, agy pass), owner approved; 1:36 pilot passed first. Mostly wordless (8 lines + hummed lullaby + close), H3 for people / Wan for objects on Modal, ElevenLabs SFX; ≈ $7.6 all-in, not uploaded | Owner uploads later: thumbnail (2 options), title, `publish.yaml`, Studio checklist (altered content: Yes), schedule |
| 11 | **Recipe from the owner's own footage:** Protein Bomb లడ్డూ — no-sugar dry fruits & nuts laddu (long, **3:51** v3) | `videos/2026-12-04/nuts-laddu/` | **v3 approved 2026-12-04** (channel watermark, −13.8 LUFS, agy passes); thumbnail A (AI-restyled from own photo) picked; `publish.yaml` validated; spend 1,627 ElevenLabs chars + $0.04 | Owner uploads later; slot proposed Sun 13 Dec 2026 18:00 IST (owner to confirm); playlist "Healthy recipes" |
Suggested order: #2 (Short) → #1 (6 Dec) → #3 → #7 (20 Dec) → #8 (after 20 Dec) → #4 → #5.

## 6. Owner to-do (things only the owner can do)

- [ ] Connect the account to social-engine: `social auth --account deveekitchen` and `social login --account deveekitchen` (DeveeKitchen is a Brand Account; see social-engine `docs/usage.md` "Brand Account managers").
- [ ] Read Studio: monetisation status, 28-day CTR, average view duration, 30-second retention → `videos/2026-11-25/tiffin-centre-teardown/research.md` "Channel baseline".
- [ ] Read Studio → Audience → best day/time; fix the long-form slot.
- [ ] Watch the tiffin cut end to end with sound; sign `research.md` (`verified_by`, `verified_on`).
- [ ] Send the Telangana district → dish pairings.
- [ ] Optional: tidy legacy playlists (§2.4).

## Change log

| Date | Change | Where |
|---|---|---|
| 2026-11-30 | Kit written: About, keywords, settings, playlists, layout, upload defaults | this file |
| 2026-11-30 | Banner redone on illustrated PoYo art; chips and keywords broadened to food history / food economics / recipes explained | this file, banner |
| 2026-11-30 | Tiffin teardown uploaded via Studio and scheduled (6 Dec 18:00 IST); playlist `ఫుడ్ వెనుక లెక్కలు \| Food, Explained` created | Studio |
| 2026-11-30 | Gated build path + per-video `checklist.md`; script gate (hook, complete economics, facts, narration), stock-video rules, AI-image watermark clean-up — all in skill `deveekitchen-video` | skill |
| 2026-11-30 | Long videos 3–5 min; hook overlay timed beats up to 12 s (video-editor) | this file, skill |
| 2026-11-30 | Tiffin thumbnail v2 (illustrated counter, PoYo) live; 10-s stock-video hook rule; skill `deveekitchen-video` added | Studio, this file, skill |
| 2026-11-30 | **Applied live in Studio** (owner's Chrome): banner (tiffin table), About, 17 keywords, trailer removed, upload defaults (Private, Howto & Style, Telugu video + metadata language, base tags, AI-voice footer, comment moderation Basic). Verified via Data API. Home sections kept as they were (all food); new playlist sections wait for their first public video. Featured-for-returning video still the old chicken starter | Studio |
| 2026-12-01 | Pipeline refreshed (tiffin `-P7WiDK3RiE`, biryani `GU13QeY3S2g` scheduled); #8 head-to-head reuse Short planned for after 20 Dec | this file |
| 2026-12-02 | Tea stall long (#9) built: angle "where does ₹15 go" after the competitor check; sticker icons + motion; v1 approved and packaged for 3 Jan | this file, skill |
| 2026-12-02 | New lane pilot #10 "90s వంటింటి కథలు" (power-cut dinner) planned: Telugu-dialogue gap in the cozy-1990s format, avakaya rejected (Funmoji 2D) | this file |
- 2026-12-03: row 10 — కరెంట్ పోయింది pilot (1:36) passed, then episode 1 (3:05) finished and approved; upload later.
- 2026-12-04: row 11 — first recipe cut from the owner's raw footage (laddu), GPU build ~4.6 min; channel watermark rule for every video (crop-proof placement from the next video).
