# Swiggy biryani order — research (gate 2)

**Question:** you pay about ₹351 for one chicken biryani on Swiggy in Hyderabad. Who gets how much — the
restaurant, Swiggy, the rider, the government — and what does the restaurant owner actually keep?
**Method:** one typical order from a neighbourhood biryani restaurant (not a premium brand), modelled from
public figures checked on 2026-11-30. Estimates are labelled. The model is `tally.py` (tests in
`test_tally.py`); the script quotes its output only.
**Not advice:** reporting, not business or financial advice. Swiggy's terms vary by city and contract.

## Figures

| id | label | value | unit | source | source_date | basis |
|----|-------|-------|------|--------|-------------|-------|
| F1 | Platform fee (customer, incl. GST) | 17.58 | ₹/order | Business Today 2026-03-24 "Swiggy hikes platform fee to ₹17.58 per order" https://www.businesstoday.in/technology/story/swiggy-hikes-platform-fee-to-rs-1758-per-order-follows-zomatos-recent-increase-522031-2026-03-24 ; Telangana Today same day | 2026-11-30 | published |
| F2 | GST on restaurant food via apps | 5 | % of food | Collected and paid by the app under CGST s.9(5), no ITC. Tally Solutions guide https://tallysolutions.com/gst/gst-on-restaurant-services-dine-in-vs-takeaway-vs-delivery-apps/ | 2026-11-30 | published |
| F3 | GST on delivery fee | 5 | % | Notif. 06/07/09-2026 CT(Rate), 27 Oct 2026, effective 1 Nov 2026 (57th GST Council, 8 Oct 2026); was 18% from 22 Sep 2025. Taxscan https://www.taxscan.in/gst/gst-council-recommends-5-gst-without-itc-on-delivery-services-through-e-commerce-platforms ; Kotak Neo https://www.kotakneo.com/news/tax/gst-reforms-set-uniform-rate-for-delivery-and-cab-platforms/ — **verify notification text** | 2026-11-30 | published |
| F4 | Commission on restaurants | 22 | % of food value | Industry range 15–25% (17–25% Inc42; 18–25% StartupTalky https://startuptalky.com/food-delivery-apps-charges); Zomato total capped at 30% (Outlook Business 2025-06-10). Swiggy has no public rate card | 2026-11-30 | estimate |
| F5 | GST on commission and fees | 18 | % | Standard rate on the app's service to the restaurant | 2026-11-30 | published |
| F6 | Collection (payment) fee | 2 | % of food value | Swiggy introduced 2% collection fee, Dec 2023 (Inc42 https://inc42.com/buzz/swiggy-follows-zomatos-footsteps-introduces-2-collection-fee-on-restaurant-partners/ ; YourStory 2023-12) | 2026-11-30 | published |
| F7 | App menu mark-up vs dine-in | 11 | % | Jefferies survey, 80 restaurants / 8 cities: 80% price higher online, average premium 10–11% (Business Standard 2024-09-16; Inc42) | 2026-11-30 | published (2024) |
| F8 | Dine-in price, chicken dum biryani (single) | 260 | ₹/plate | Neighbourhood Hyderabad restaurant. Range: ₹99 street "biryani points" (Telangana Today) to ₹409 Paradise Gachibowli (EazyDiner 2026). LPG-linked hike of ₹30–40 discussed (Telangana Today 2026-05-02) | 2026-11-30 | estimate |
| F9 | Chicken, skinless, Hyderabad | 280 | ₹/kg | Oneindia daily rate, 30 Nov 2026 (flat ₹280 since 20 Nov) https://www.oneindia.com/skinless-chicken-price-in-hyderabad.html | 2026-11-30 | published |
| F10 | Basmati (biryani grade, 30 kg bag) | 100 | ₹/kg | Hyperpure Hyderabad: Only Biryani XXXL ₹99/kg, Al Noori 1401 ₹96.5/kg, Rehaan ₹103.8/kg; IndiaMART Abida 1121 ₹103/kg (cached listings) | 2026-11-30 | published |
| F11 | Commercial LPG 19 kg, Hyderabad | 3081 | ₹/cylinder | Goodreturns (tiffin research R1) | 2026-11-25 | published |
| F12 | Biryani container 500 ml with lid | 8.54 | ₹/pc | Hyperpure Damati 500 ml rectangle (best rate ₹8.02) | 2026-11-30 | published |
| F13 | Biryani master / cook pay, Hyderabad | 35000 | ₹/month | Jobhai/Freshersworld listings: cooks ₹25–40K (Madhapur, Jubilee Hills); undated | 2026-11-30 | estimate |
| F14 | Rider pay per order | 50 | ₹/order | Swiggy (older statement): most Hyderabad partners earned "over ₹65 per order"; Samir Arora math ₹38/order (Outlook Business 2025-06-10). Midpoint | 2026-11-30 | estimate |
| F15 | Swiggy food delivery profit | 3.4 | % of GOV | Swiggy Q2 FY27 (Jul–Sep 2026): food GOV ₹10,054 cr (+17.7%), Adj. EBITDA ₹341 cr = 3.4% of GOV (shareholder letter via Investywise; YourStory 2026-10) | 2026-11-30 | published |
| F16 | Delivery fee (customer, non-member, ~3–4 km) | 30 | ₹/order, incl. GST | Distance-based; Swiggy One members pay none. No public rate card | 2026-11-30 | estimate |

## Facts for the script (sourced)

- India ordered **93 million biryanis on Swiggy** in 2025 (1 Jan–30 Nov): 194 a minute, ~3 every second;
  chicken biryani 57.7M; 10th straight year at No. 1 (Swiggy "How India Swiggy'd 2025" press release).
- **Hyderabad = over 18% of all biryani orders in India** on Swiggy (same report; Deccan Chronicle).
- Platform fee history: ₹2 when it started (2023) → ₹12 → ₹14 (Aug–Sep 2025) → **₹17.58 (Mar 2026)**.
- Delivery-fee GST: 18% from 22 Sep 2025 → **5% from 1 Nov 2026**.
- Jefferies: **8 in 10 restaurants** list higher prices on apps than on their own menu.
- Swiggy's own food-delivery profit: **3.4% of order value** (Q2 FY27).
- More than 1,000 Bengaluru restaurant owners threatened to delist from both apps from 15 Aug 2026 over
  commissions and discount costs (Sahi / The News Minute) — context only.

## Estimate ledger (per plate unless said)

| Assumption | Value | Basis |
|---|---|---|
| Chicken per plate (raw) | 200 g | 2–3 pieces in a single; F9 |
| Basmati per plate (raw) | 160 g | F10 |
| Oil + ghee | ₹8 | ~20 ml blend |
| Onion, curd, spices, mint, saffron colour | ₹14 | |
| Mirchi ka salan + raita | ₹10 | |
| Wastage | 5% of ingredients | unsold handi, returns |
| Gas | ₹5 | one 19 kg cylinder (F11) ≈ 600 plates of dum + salan |
| Packaging (app orders only) | ₹14 | container F12 ₹8.54 + 2 cups ₹3 + bag ₹2.5 |
| Plates a day | 250 | 150 app + 100 dine-in (60% app) |
| Fixed costs a month | ₹4,15,000 | rent ₹1,00,000 (~1,000 sq ft); staff ₹2,00,000 (master F13 + 2 assistants + 5 servers/cleaners); power/water ₹40,000; app ads + misc ₹35,000; owner's own time priced at ₹40,000 |
| Days open | 30 | |
| Restaurant-funded coupon (what-if) | ₹40 | "₹40 off" style offer; Jefferies average platform discount 11% |

## Model output (`python3 tally.py --table`, 2026-11-30; app price rounded to ₹289 as on a menu)

| Line | ₹ |
|---|---:|
| F8 Dine-in price | 260.00 |
| F7 App mark-up (11%) | 29.00 |
| App price | 289.00 |
| F2 Food GST (5%) | 14.45 |
| F1 Platform fee (incl. GST) | 17.58 |
| F16 Delivery fee (incl. GST) | 30.00 |
| **Customer pays** | 351.03 |
| F4 Commission (22%) | 63.58 |
| F5 GST on commission (18%) | 11.44 |
| F6 Collection fee (2%) | 5.78 |
| F5 GST on collection fee (18%) | 1.04 |
| **Restaurant payout** | 207.16 |
| Food cost (ingredients + gas) | 114.20 |
| Packaging | 14.00 |
| Fixed per plate | 55.33 |
| **Owner keeps, app** | 23.62 |
| **Owner keeps, dine-in** | 90.47 |
| Government (all GST) | 31.05 |
| F14 Rider | 50.00 |
| Swiggy gross (ex-GST) | 112.83 |
| F15 Swiggy profit (3.4% of customer pays) | 11.94 |
| Owner keeps with ₹40 coupon | -5.05 |
| App contribution (ex fixed) | 78.96 |
| Dine-in contribution (ex fixed) | 145.80 |
| Weighted contribution per plate (60/40) | 105.69 |
| Break-even plates/day | 130.88 |
| Kept per day (150 app + 100 dine-in) | 12,589.95 |
| Kept per month (×30) | 377,698.40 |
| Fixed costs per month | 415,000.00 |
| Fixed: rent/month | 100,000.00 |
| Fixed: staff/month | 200,000.00 |
| Fixed: power/water/month | 40,000.00 |
| Fixed: ads+misc/month | 35,000.00 |
| Fixed: owner's time/month | 40,000.00 |
| Owner keeps, app @ 18% commission | 37.26 |
| Owner keeps, app @ 22% commission | 23.62 |
| Owner keeps, app @ 25% commission | 13.39 |

The surprise: of ₹351, the owner keeps about ₹24 — less than the rider (₹50) and the government (₹31) —
and Swiggy itself only about ₹12. The biggest share is the food itself (₹114). A ₹40 coupon turns the
order into a loss. The same plate eaten in the restaurant keeps the owner about ₹90.
