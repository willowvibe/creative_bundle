# Where does ₹15 go? Research and sources (checked 2 Dec 2026)

Owner's pick on 2 Dec 2026: we follow one ₹15 roadside cup of chai and show who gets how much of it. Our old angle,
how much the owner keeps, was dropped because Nihar Explains and Vikram Business Talks already made it in Telugu
(see `notes.md`).

Every number on screen comes from `tally.py`. Estimates are labelled **అంచనా** on screen and in the description.

## Inputs

| # | Input | Value | Source | Strength |
|---|---|---|---|---|
| F1 | Cup price, Hyderabad roadside | ₹15 | Pilot assumption. Irani cafés charge ₹25 (Telangana Today, 2024); roadside stalls charge ₹10–15 | అంచనా |
| F2 | Cups a day | 400 | Pilot. The viral 400-cup claim is in Storyboard18 (Jul 2026), as cited by Nihar | అంచనా |
| F3 | Milk, Vijaya standardised | ₹70/L (₹35 per 500 ml from 17 Oct 2026) | Deccan Chronicle, "Vijaya Dairy hikes milk prices by Re 1 from October 17"; Nihar's sources (Siasat, 16 Oct 2026) | medium. Loose buffalo milk costs ₹78–88/L (Sunday Guardian, Sep 2026), so ₹70 is the low end |
| F4 | Milk per cup | 60 ml | Pilot recipe | అంచనా |
| F5 | Farmer's share of the consumer rupee for milk | 75% | Amul/GCMMF 80–85% (Jayen Mehta, Rural Voice); 71–75% (Dr Sodhi, ICA presentation); ~80% across several studies (Business Standard) | medium. These are cooperative self-reports; we use the low end |
| F6 | Tea powder | ₹189/kg (Tata Agni 1 kg) | Hyperpure listing, as cited by Nihar (10 Nov 2026) | medium |
| F7 | Tea per cup | 2.5 g | Pilot recipe | అంచనా |
| F8 | Green leaf per kg of made tea | 4.3 kg | 23% factory out-turn (Assam plantation study, rfppl IJPS 2016); Assam stats report ratio 0.243 → 4.1 kg | medium |
| F9 | Assam tea plucker daily wage | ₹280 (Brahmaputra valley, from 1 Apr 2026) | Sentinel Assam; Outlook Business; India Today NE (cabinet, Feb 2026) | strong |
| F10 | Green leaf plucked a day | 25 kg | Assam Tribune (plucker productivity "25 kg or less"); Akshayakalpa feature (25 kg target) | medium |
| F11 | Sugar, bulk | ₹45/kg | IndiaMart Hyderabad (pilot, 12 Nov 2026) | medium |
| F12 | Sugar per cup | 8 g | Pilot recipe | అంచనా |
| F13 | Sugarcane FRP 2026-27 | ₹365/quintal at 10.25% recovery, from 1 Oct 2026 | Cabinet (CCEA), 5 May 2026; Rural Voice; Angel One | strong |
| F14 | Commercial LPG 19 kg, Hyderabad | ₹3,094 (Dec 2026); ₹3,081 in Nov | Goodreturns LPG price in Hyderabad, read 2 Dec 2026 | strong for the month. It changes on the 1st of every month |
| F15 | GST on commercial LPG | 18% (inside the price) | GST rate schedule | strong |
| F16 | Cylinder lasts | 5 days | Pilot | అంచనా |
| F17 | Paper cup | ₹0.60 | Pilot; Business Raaz short ("10,000 cups → ₹6,000") | weak, అంచనా |
| F18 | Helper | ₹600/day | Pilot | అంచనా |
| F19 | Spot rent | ₹9,000/month → ₹300/day | Pilot | అంచనా |
| F20 | Work day | 5 AM–9 PM, 16 h | Pilot; Nihar's day runs 5 AM–10:30 PM | అంచనా |

**Left out, with reasons:**
- **Water:** about ₹50/day in cans, which is 12 paise a cup and under 1% of the price. It is named in the description.
- **Power:** none, because the stall runs on LPG.
- **Licence:** the GHMC street-vending fee is small and varies.
- **Wastage:** it would make the video longer without changing who gets the most. We say so in one line if agy asks.

## The split of one ₹15 cup (from `tally.py`)

From `python3 tally.py --table` (checked 2026-12-02). The screen rounds each row to paise, and the rows add up to exactly ₹15.00.
The on-screen month is ₹2,228 × 30 = ₹66,840, said aloud as "దాదాపు ₹67,000".

| Who | ₹ | % |
|---|---:|---:|
| అన్న | 5.57 | 37.1% |
| పాల రైతు | 3.15 | 21.0% |
| గ్యాస్ | 1.55 | 10.3% |
| హెల్పర్ | 1.50 | 10.0% |
| డెయిరీ | 1.05 | 7.0% |
| అద్దె | 0.75 | 5.0% |
| పేపర్ కప్పు | 0.60 | 4.0% |
| టీ పొడి కంపెనీ | 0.35 | 2.3% |
| చెరకు రైతు | 0.28 | 1.9% |
| టీ ఆకు కోసే అక్క | 0.12 | 0.8% |
| చక్కెర మిల్లు | 0.08 | 0.5% |

| Metric | Value |
|---|---:|
| Anna per day (400 cups) | ₹2,228.20 |
| Anna per month (×30) | ₹66,846.00 |
| Anna per hour (16 h) | ₹139.26 |
| Plucker's day wage in cups | 50.3 cups |
| Anna's month if milk rises ₹2/L | −₹1,440.00 |

## Weakest inputs (say అంచనా)

- Cups a day, cup price, recipe, helper, rent and cylinder days all come from the pilot.
- The 75% farmer share is a cooperative figure. Vijaya's own split is not published.
- The plucker's share assumes an Assam estate. A small grower who sells leaf earns ₹11–18/kg (2025), which works out
  to about the same few paise a cup.

## Sign-off

- verified_by: owner (watched v1 end to end with sound and approved it)
- verified_on: 2026-12-02
