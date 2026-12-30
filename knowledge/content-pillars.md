# Content pillars and weekday calendar

All times are Asia/Kolkata (IST). Posts go out Monday–Friday at 08:00. Nothing on Saturday or Sunday.

**Weekly sequence from the 5 Jan 2027 batch (Shweta, 30 Dec 2026)** replaces the older one below wherever they differ:

| Day | Category key | What the post is | Built from | Research |
|---|---|---|---|---|
| Mon | `client_story` | One client's **exact problem and how it was solved**, told as a story (STAR + lesson) | `case-bank-clients.md` (confidentiality rules apply), Fathom for her phrasing | When the lesson makes a factual claim |
| Tue | `personal_story` | Shweta's own story: **her past, her present or her future plans** (story arc) | `story-bank-personal.md`; future plans only as she has stated them (e.g. P06, P07, P10) | Not normally |
| Wed | `client_takeaways` | **Something to save**: a checklist, steps or mistakes, drawn from what she has seen across her clients | One or more cases from `case-bank-clients.md` (C ids in `story_ids`, BLOCK without) | For any general factual claim |
| Thu | `trending` | **What trended in fitness/health in the previous week**, and her honest take on it for women like her audience | A trend seen in the 7–10 days before the batch Tuesday (`trend` field + a source with a `published` date in that window, BLOCK otherwise) | **Required** |
| Fri | `myth_busting` | **One myth, broken with a bold claim that is true.** Controversial is fine; wrong is not | `myth`, `truth` and `evidence_strength` (strong / well_established / guideline, BLOCK otherwise) | **Required**, strong evidence only |

Rules that still apply to every day: never invent facts, client confidentiality, health-claim rules (no dosing, never discourage
medication, no "cure"), Humanizer, and her photos on every day. Thursday and Friday keep the plain-words rule (no exact numbers,
links or study names in the post; sources stay in the record and email) and should still be tied to a client problem or her own
story where one fits (WARN, not BLOCK, from 5 Jan 2027).

### Older sequence (Nov–Dec 2026, kept for reference)

| Day | Category key | Objective | Main sources | Research |
|---|---|---|---|---|
| Mon | `personal_story` | Connection and trust | `story-bank-personal.md` | Not normally |
| Tue | `client_story` | Credibility | `case-bank-clients.md` (+ Fathom once it works) | When the lesson makes a factual claim |
| Wed | `educational` | Authority | `beliefs-and-methodology.md`, explained through a client example from `case-bank-clients.md` | Yes, for any factual claim |
| Thu | `save_worthy` | Bookmarks and shares | Current topic (last 7–30 days), told through a client problem or her own story; no numbers, links or study names in the post | **Required**, deep research (sources stay in the record and email) |
| Fri | `health_wellness` | Awareness, healthier decisions | **Story first** (since 15 Dec 2026): a personal story or client case opens the post, then credible medical sources in plain words; no numbers, links or study names in the post; `story_ids` required | **Required** (sources stay in the record and email) |

## Topic pillars (rotate, track balance in the index)
1. **Thyroid & Hashimoto's**: conversion, antibodies, labs beyond TSH, medication timing, iodine.
2. **PCOS & insulin resistance**: fasting insulin, HOMA-IR, prediabetes window, cycles.
3. **Perimenopause**: the 40s transition, progesterone, sleep, cravings, heavy bleeds.
4. **Gut health**: acidity, constipation, infections, why "healthy" foods can backfire.
5. **Iron, B12, vitamin D**: the deficiency triad in Indian women; why levels won't rise.
6. **Strength, fat loss & body composition**: lifting at 40, steps, protein for vegetarians.
7. **Sleep, stress & cortisol**.
8. **Mental health & the emotional side**: fear of medication, guilt, privately managing symptoms.
9. **Women's health system & self-advocacy**: what to ask your doctor, "normal" reports.
10. **Founder & coach life**: building the practice, mistakes, honesty (Monday only, at most 1 in 4 Mondays).

Balance rules (enforced by `python -m engine gaps`):
- The same pillar no more than 2 times in any rolling 5 posts.
- Every pillar from 1 to 9 appears at least once every 4 weeks.
- A personal or client story can't repeat for 8 weeks. A topic angle can't repeat for 6 weeks.

## Thursday formats (rotate)
Checklist · lab panel "ask your doctor" list · mistakes to avoid · step-by-step · comparison table (as text) · do's and don'ts · "what X actually means" decoder · a recent guideline explained in plain words.

Thursday rule (18 Nov 2026): the research shapes the advice but never appears as numbers, links or study names in the post. Open with the client's or Shweta's problem, then the checklist.

## Friday topic pool (start here, research before use)
Mental health · gut health · menstrual health · hormonal health · women's health · sleep · stress · nutrition · exercise · preventive screening. Prefer timely hooks: awareness months (e.g. September PCOS Awareness Month, January Thyroid Awareness Month, October Menopause Awareness Month / 18 Oct World Menopause Day, 14 Nov World Diabetes Day), new guidelines and major studies.

Allowed sources (in order): systematic reviews and peer-reviewed studies (PubMed), WHO, ICMR / Indian government health bodies, NIH/NHS/CDC, professional societies (Endocrine Society, ATA, Menopause Society, ESHRE PCOS guideline), established medical institutions (Mayo, Cleveland Clinic, Harvard Health). **Not** blogs, influencers or supplement sellers.
Every Friday and Thursday post states evidence strength honestly ("early research suggests…" vs "well established"); on Thursdays and Fridays, in words, without figures or citations.
