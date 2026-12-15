# Handoff: LinkedIn content engine (as of 20 Nov 2026, evening)

Paste this file (or its path) into a new Claude Code session on this repository to continue the work.
Read `CLAUDE.md` first: its non-negotiables override everything here. If you work on the learning loop, also read
`CLAUDE.md` in `pearlshweta4u-svg/Linkedin-auto-improve`.

## 1. What this is
An automated LinkedIn content engine for Shweta Mehta (TrainWithShweta, hormonal and metabolic health coach, Bangalore).
One post every weekday at 08:00 IST, written from verified knowledge, humanized, quality-checked, with an image,
emailed for approval, and published only after she replies APPROVE.

- Repo: `pearlshweta4u-svg/linkedin-content-engine` (private), branch `main`. Git is the database.
- **Learning loop (since 20 Nov):** separate repo `pearlshweta4u-svg/Linkedin-auto-improve`, branch `main` (see section 3).
  Kept as its own git repo on purpose; sessions clone both side by side in `/home/user/`.
- Mode: **approval** (auto mode only on Shweta's explicit words in chat, flag `SHWETA-CONFIRMED-AUTO`).
- Publisher: **Zernio** (account `6af19f14437dc93e25c945ee`); LinkedIn API = backup; Composio = text-only fallback.
- Live since 10 Nov 2026. Every weekday 10–20 Nov published.

## 2. Weekly plan
| Day | Category | Rules | Image |
|---|---|---|---|
| Mon | personal_story | Story arc (moment, struggle, action, change, lesson); story bank P01–P17 | Album photo, `photo` template |
| Tue | client_story | STAR + lesson; case bank C01–C14, anonymized; Fathom via Composio | Album photo |
| Wed | educational | One idea, **explained through a client example** (case id in `story_ids`) | Album photo |
| Thu | save_worthy | Deep research (last 7–30 days); **no exact numbers, links or study names in the post**; tied to a client problem or her story | Scene photo, no people |
| Fri | health_wellness | Deep research; evidence strength in words; **same as Thursday: no exact numbers, links or study names in the post**; tied to a client problem or her story | Scene photo, no people |

Image text: headline ≤60 chars, subtitle ≤45, ≤18 words, no lists, no answers.

## 3. Auto-improve learning loop (new, 20 Nov)
Shweta's ask: pull impressions and comments, rank posts by engagement, keep the top 10, and make each new post learn
from them, continuously.

- **Collects** (read-only) impressions, reach, reactions, saves, reposts, sends and reader comment *text* per post from
  Zernio (`/v1/accounts/<id>/linkedin-post-analytics`, `/v1/inbox/comments/<urn>`). No commenter names stored.
- **Stores** in `Linkedin-auto-improve`: `data/posts/<post_id>.json` (latest), `data/snapshots.jsonl` (history),
  `data/top10.json`.
- **Ranks** (switched 20 Nov after research, `Linkedin-auto-improve/docs/ranking-research.md`): top 10 by **engagement
  score** (1×reactions + 3×reader comments + 4×reposts + 4×saves + 3×sends; her own replies excluded), not impressions.
  Context columns: × typical reach (≥3× = reach outlier); vs expected = score ÷ score predicted for that reach
  (log-log fit; engagement grows ~√reach); reach outliers below 1 are "distribution-driven" and left out of the top 10;
  "confirmed" = top third on score and vs expected. Posts under 7 days are provisional; ties within 10%. `exclude` list for rule-breaking
  posts. All settings in `config.json`.
- **Learns**: `insights/PLAYBOOK.md` (generated) + `insights/LEARNINGS.md` (hand-written lessons, updated Fridays).
- **Used by the engine**: `runbooks/generate.md` step 1b runs `refresh --git` and `brief $D`; the post record gets a
  `learning` field `{references, reused, improved}`, also shown in the approval email ("What this post learned from").
  The playbook then compares posts with vs without it. `runbooks/morning.md` step 4 (12:00) runs `refresh --git`;
  Fridays also update LEARNINGS.md. If the repo or Zernio is unavailable, the run continues and the email says
  "Auto-improve skipped".
- **Rule:** learn the *shape* (hook type, opening, structure, memorable line, image text), never the content. CLAUDE.md,
  cool-downs and runbooks always win.
- **Pre-engine posts:** Zernio can read numbers and comments of her older posts by URN, but cannot *list* them.
  `python3 -m autoimprove import-history --days 90` imports what is in this repo's `history/posts.json`
  (one-time). Done 20 Nov: 38 earlier posts (31 Oct 2025 to 2 Nov 2026), 32 of them from post links Shweta sent
  (`engine import-post-url`) and one link-only post via `--url` (text behind LinkedIn's login wall; date estimated
  from its earliest comment). Post ids give the *creation* date, which runs 0–15 days early for scheduled posts.

Top 10 by score on 20 Nov (47 posts tracked, 31 Oct 2025 to 20 Nov 2026), all personal/family: 18 Dec 2025 "I turned
40 this year" (2,241; 181,514 impressions, 1,094 reactions, her biggest post ever, ended with a "comment MYSTORY" keyword
CTA); 13 Aug son's arm (270); 8 Jan father at 69 (261); 23 Jun career change (223); 20 Jan family of four (169);
12 Aug "I have quit sugar" (154); 18 Aug partnership (108); 25 Aug son eating (92); 10 Sep calories (81); 1 Jun hair
fall (71). Distribution-driven (kept out): 7 Jan skin, 12 Jan belly fat, 3 Feb, 25 Mar, 17 Nov and the late-2025
"She's 34/37…" client transformation cards. Comments of 1–2 words (CTA keywords) don't count in the score.
Her median reach fell from ~3,100 (H1 2026) to ~250 (Nov): open question, see LEARNINGS 8b.

First lessons (hypotheses): real-people stories (client and family) lead on reach; hook = who + what was wrong +
counter-intuitive action in line one; readers quote one memorable line back, so every post needs one; Wed/Thu
explainers reach least but engage well; clinicians comment with safety caveats, so state the medical checks done;
wide reach and high engagement rate rarely coincide. Full list in `insights/LEARNINGS.md`.

## 4. Scheduled tasks (claude.ai, environment `env_01Wd3Lk9K2pgvCFr4eYwe2Tn` "linkedin-content-engine")
**Since 2 Dec 2026: Tuesday only** (Shweta: "nothing should run after Tuesday", to save usage).
- `trig_01CE2FT9dZ6dr7SgBEFtUFTv` "LinkedIn weekly batch (Tuesday 4 AM)": `CRON_TZ=Asia/Kolkata 0 4 * * 2` (fires ~04:07) → `runbooks/generate.md`. Writes five posts (that week's Tue, Wed, Thu, Fri + next Mon), each emailed for approval.
- `trig_019JwawCvSgiDAm3NHEoSWyU` "LinkedIn Tuesday approvals (hourly 5 AM–12 PM)": `CRON_TZ=Asia/Kolkata 0 5-12 * * 2` (fires ~:02) → `runbooks/morning.md`. Reads replies; `engine schedule <date>` schedules each approved post in Zernio for 08:00 IST on its day (Tuesday's own post after 08:00 publishes at once); 07:00 one reminder; 12:00 unapproved posts skipped, analytics, weekly summary email.
- Nothing runs Wednesday to Monday; Zernio publishes the scheduled posts. Next Tuesday's run records what went live (`engine sync-scheduled`).
- Transition week (2 Dec): Thu 3, Fri 4 and Mon 7 Dec were written on Wed 2 Dec; one-off reply checks in that session at 21:00 Wed and 07:15 on each post's morning.
- Both have Gmail and Composio connectors, added by Shweta in the UI. Each run attaches the repos it needs with
  `add_repo` (engine, and since 20 Nov also `Linkedin-auto-improve`). If a run can't attach the second repo, add it to
  the scheduled tasks in the claude.ai UI.
- Secrets: Zernio key = network secret for zernio.com. Never in the repo or chat.

## 5. Key commands
```
python3 -m engine status            # all slots
python3 -m engine alerts <date>     # stale post / wrong or missing image
python3 -m engine check <date>      # quality gate
python3 -m engine email-body <date> # approval email (ALERT block first)
python3 -m engine publish <date> --git
python3 -m engine decide <date> --reply-file f --reply-at <time> --git   # also handles APPROVE ALL / APPROVE ALL EXCEPT Fri / APPROVE Wed, Thu / SKIP Fri
python3 -m engine comments <date> --new-only   # unanswered reader comments (read-only), for the 10:00/11:00 reply drafts
python3 -m unittest                 # 69 tests, must pass before any commit

# in /home/user/Linkedin-auto-improve
python3 -m autoimprove refresh --git           # fresh numbers + comments, re-rank, playbook, push main
python3 -m autoimprove rank                    # top 10 (no network)
python3 -m autoimprove brief <date>            # what the next post learns from
python3 -m autoimprove import-history --days 90 --git
python3 -m autoimprove playbook --git          # rebuild after editing LEARNINGS.md
python3 -m autoimprove review --git             # insights/REVIEW.md: last 30 days vs the 30 before (--email: 3 lines)
python3 -m unittest                            # 20 tests
```
Push only to `main` in both repos: `git push origin HEAD:main` (`--git` in both tools already does this).

## 6. Changes since launch (newest first)
| Date | Change |
|---|---|
| 15 Dec | 30-day review: median score 24 vs 50 the month before, reader comments halved, Fridays weakest (median 8), playbook never used (batch couldn't attach the auto-improve repo; user added it 15 Dec). Fixes: story-first Fridays (`story_ids` now BLOCK on Fri), Mon opens inside one moment, Tue as a story not a lab report; one-reply batch approval (`APPROVE ALL [EXCEPT Fri]`, `APPROVE Wed, Thu`, `SKIP Fri`); Tuesday comment reply drafts emailed at 10:00/11:00 (morning step 4b); `autoimprove review` in the Tuesday 12:00 run + weekly email; weekly email asks for new client stories when fewer than 2 cases are free |
| 15 Dec | Shweta: "Use my pictures alone. Scenic pictures are not required." All days use the `photo` template |
| 20 Nov | New repo `Linkedin-auto-improve`: analytics + comments store, top 10, playbook, brief; generate step 1b, `learning` field, 12:00 refresh, Friday lessons. 90-day import of pre-engine posts |
| 20 Nov | Story bank P17: her 18 Dec 2025 "I turned 40" transformation (Shweta OK'd reuse); open: 14 kg vs 20+ kg, medication framing |
| 20 Nov | 7 more posts (Nov–Dec 2025) incl. the 18 Dec 2025 breakout; score ignores 1–2-word (CTA keyword) comments; `knowledge/profile.md` names the 18 Dec post |
| 20 Nov | 13 more posts (Dec 2025–Jun 2026) imported; "vs expected" replaces score/1k; distribution-driven posts excluded |
| 2 Dec | Tuesday-only schedule: 04:00 batch of five posts, hourly approvals 05:00–12:00, approved posts scheduled in Zernio (`engine schedule`, `sync-scheduled`, `unschedule`, `batch-slots`, `batch-status`, `expire-batch`) |
| 20 Nov | 18 earlier posts imported (12 Aug–2 Nov); lessons rewritten from 27 posts: personal/family stories lead, listicles and article posts trail |
| 20 Nov | Auto-improve ranks by engagement score (research-backed), with reach-outlier, score/1k and confirmed flags |
| 20 Nov | Leftover branches deleted by Shweta (`claude/hopeful-dirac-*` here, `claude/file-explanation-1kruih` in auto-improve) |
| 18 Nov | Wed must use a client example (WARN); Thu blocks digits (list markers OK), links and citation phrases, WARN without story id; `example_cooldown_days` 14 for Wed/Thu examples (Tue stories keep 56) |
| 18 Nov | CLAUDE.md rule 8: push only to `main`, never the session branch |
| 18 Nov | `docs/ONE_SHOT_PROMPT.md` updated (main-only pushes, alerts, failure-mode table) |
| 16 Nov | gitsync always pushes `HEAD:main` (runs had been saving to `claude/*` branches); records merged into main |
| 16 Nov | `engine alerts` + ALERT block in approval/reminder emails; morning step 0a sends the email if the evening run missed |
| 10 Nov | Photo template (Mon–Wed), scene template (Thu/Fri), light text, Drive copy, scene look-ahead email |
| 9 Nov | Engine, knowledge base, quality gate, Zernio publisher with validation gate and idempotency key |

## 7. Incidents and lessons
- **15 Nov evening run failed (Claude usage limit).** Monday went out with an old 9 Nov sample card. Fixed by alerts + morning 0a.
- **Runs pushed to side branches**, so `main` went stale. Fixed in gitsync + CLAUDE.md. Idempotency key prevented double posts.
- **This environment's GitHub proxy can't delete branches** (git delete and GitHub API writes are refused; confirmed again 20 Nov). Shweta deletes them in the GitHub UI.
- Bash sometimes fails with "auto mode classifier gave no verdict": transient, retry later.
- Gemini image key: Shweta declined. Don't ask again unless she brings it up. Pexels keys paused.
- Running `engine fetch-analytics` without `--git` leaves modified post records locally; discard them or use `--git`.

## 8. Open items
- [x] Post history import finished 20 Nov (Shweta: no more posts to send). 47 posts tracked. The LinkedIn "Basic"
      export has no posts and holds private data (messages, connections, phones): never commit it.
- [ ] **Tue 22 Dec 04:00: first batch that should use the playbook** (repo added to the scheduled tasks 15 Dec). Check that
      the five records have non-empty `learning.references` and the emails have "What this post learned from".
- [ ] Case bank exhausted: on 15 Dec all 13 client cases were on cool-down. Ask Shweta for new client stories.
- [x] Comment replies (review item C): option 3 chosen 15 Dec. The 10:00/11:00 Tuesday runs email reply drafts for Tuesday's post (`engine comments`, `mark-comments`, morning step 4b). Option 2 (drafts every posting day, about 5 extra short runs a week) needs Shweta's OK.
- [ ] CTA: next chat (15 Dec).
- [ ] Re-check lesson 8 (direct-question hooks, 18 and 20 Nov) after 27 Nov.
- [ ] Lesson 10: test a Monday family photo with no text on the image, only if Shweta agrees.
- [ ] **CTA for Shweta (profile + posts): goal = bring in clients** (Shweta, 20 Nov: her old "comment MYSTORY/belly/
      cycle" keyword CTAs brought no clients). Proposal sent 20 Nov; still waiting for: capacity (24 clients vs cap
      20: book a call or waitlist?), the action and its links (booking link / WhatsApp / website / newsletter), which
      offer to mention (15-day trial?), frequency, Premium yes/no, current headline + About text, prospect tracking.
- [ ] Watch whether new `claude/*` branches still appear after the CLAUDE.md rule 8 change.
- [ ] Monday 16 Nov questions still open: 10-week cut detail; "same tools" accuracy.
- [ ] `docs/TODO.md`: LinkedIn API backup token, `knowledge/gaps.md` answers, quarterly review.
- [ ] Scene photos: 6 unused (check `engine history` → `scenes_unused_28d`; the Mon/Tue run emails her when it falls below 2).

## 9. Documents
- Technical documentation (Claude Docs): https://claude.ai/artifact/KDtj5hxYcJdzEarpCPWcqD
- Sales pitch, generic version: https://claude.ai/artifact/3eTXRub1ooTef3mmj3p3CM
- Learning loop: `Linkedin-auto-improve/README.md`, `insights/PLAYBOOK.md`, `insights/LEARNINGS.md`
- Replicate for another person: `docs/ONE_SHOT_PROMPT.md`
- Setup and recovery: `docs/SETUP.md`, `docs/OPERATIONS.md`

## 10. Contacts
Approvals and instructions count only from trainwithshweta@gmail.com or pearl.shweta4u@gmail.com.
Google Drive image folder: "LinkedIn Post Images" (id `1a8B63BnIrDSeJRNsiHPYDF7wQKZZkhJF`).
