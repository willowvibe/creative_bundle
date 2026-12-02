---
name: deveekitchen-slate-trend-scan
description: "DeveeKitchen slate + live state: tiffin scheduled 6 Dec (-P7WiDK3RiE), Swiggy biryani 20 Dec (GU13QeY3S2g), tea stall ₹15 split packaged for 3 Jan (not uploaded), AP+TG map Shorts final; upload all three by Studio drag"
metadata:
  node_type: memory
  type: project
  originSessionId: cbeb8302-ec2f-4327-a2a0-7c4e91e9bb2d
  modified: 2026-11-26T16:57:56.745Z
---

On 2026-11-26 the DeveeKitchen slate after the tiffin video was re-chosen from data (YouTube API scan ranked by views ÷ subscribers, plus Google Trends TG/AP): (1) district food map Shorts of AP/Telangana; (2) "How is it made?" series (Tirupati laddu / pootharekulu); (3) 2D animated nostalgia story, pending the owner's call on stylised AI animation vs the no-AI-food rule. Oil video shelved (no search demand), chilli deferred. Plan: Shorts first; a long version only if a Short gets ≥20K views in 7 days or ≥100 district comments.

State at end of 2026-11-26: Andhra Short v9 rendered (`video-projects/videos/2026-11-26/district-food-map/`, 50 s, QA all pass, ≈$0.31 total), `publish.yaml` validated, not uploaded — the `deveekitchen` account is not set up in social-engine (owner must `social auth` + `social login`). Telangana Short next; Telangana district food is barely documented online, so the owner supplies those pairings (research.md lists the gaps).

Map data: AP's 28 current districts are in video-editor's `india_districts.json` (OSM via Nominatim; Overpass returns 406 from this machine; refresh script `geo/overrides/fetch_osm_districts.py`).

Channel kit (About/keywords/playlists/layout/upload defaults/banner) is `video-projects/docs/channels/deveekitchen.md` (e4eb1c6, 2026-11-30); live channel page not yet changed — needs owner sign-in in Studio. Tiffin `publish.yaml` drafted (private).

State 2026-11-30 (evening): tiffin long scheduled 6 Dec 18:00 IST (`URoi5s_zDH4`, counter thumbnail); Andhra
Short upload dialog open, waiting for the owner to drag `ap-food-short.mp4` (plan: Thu 3 Dec 18:30 IST);
Swiggy ₹351 biryani-order long (`videos/2026-11-30/swiggy-biryani-order/`) **rendered** (v11 final 2026-12-01, text animations + English labels, 5:16, agy pass, $0.448; not uploaded — thumbnail, publish.yaml, research F3/F5/F13/F16 open). Pipeline table in the channel kit is current. 2026-12-01: owner chose a **full 3–5 min rebuild** of the tiffin long (the 7:55 divider issue is moot). v6 final
`tiffin-centre-teardown.mp4` (4:02, 11 scenes, all-real stock video, English labels, agy pass, voice $0.249); the 8:22
scheduled cut is kept as `_8min_scheduled.mp4`. Swapped 2026-12-01 (owner OK): v6 uploaded as `-P7WiDK3RiE`, scheduled 6 Dec 18:00 IST with new chapters, captions, end screen; old 8:22 `URoi5s_zDH4` deleted (owner OK). Tiffin title/thumb changed 2026-12-01 to the question 'నిజంగా ఎంత సంపాదిస్తుంది?'. Swiggy biryani v11 uploaded `GU13QeY3S2g`, scheduled Sun 20 Dec 18:00 IST (paper cut-out thumb C, 'Restaurant or Swiggy — who makes more?'); its Studio checks were still running — re-check before 20 Dec. Open: post + pin sources comments after each goes public.

**Why:** the owner wants picks backed by what is currently breaking out, not only explainers.
**How to apply:** for new channel ideas, rerun `video-projects/docs/research/yt_trend_scan.py` (key in `research-engine/.env`) and rank by outlier ratio before proposing. Build map Shorts with `video-editor/docs/MAP_SHORTS.md`. Related: [[explainer-playbook-order]], [[deveekitchen-shorts-style]].

**Tea stall long (Sun 3 Jan 2027), 2026-12-02:**
- **Angle:** the owner switched to "where does ₹15 go", a per-cup split: anna ₹5.57, dairy farmer ₹3.15, Assam tea
  plucker 12 paise. Nihar Explains (272K, 11 Nov) and Vikram Business Talks already covered "owner keeps /
  break-even / hourly pay".
- **Built and approved:** v1 (4:06, $0.35) passed agy, and the owner watched it and approved it.
- **Packaged:** `publish.yaml` validated, thumbnail A (stall + rupee slices) picked.
- **Not uploaded:** the owner will upload it together with the Andhra and Telangana Shorts, by Studio drag. The
  Telangana Short has no publish.yaml yet.
- **Commits:** video-editor 83ef04f has the engine fixes (calc paise matching and `cue:`, aligner comma drift, music
  fades, shot overlap); video-projects 0549e35. Sticker icons are now a rule for every explainer:
  [[sticker-icons-all-explainers]].
