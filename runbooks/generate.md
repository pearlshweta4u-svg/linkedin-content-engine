# Runbook: weekly batch generation (Tuesday 04:00 IST)

Since 2 Dec 2026 (Shweta: "both run on Tuesday morning 4 AM, nothing should run after Tuesday", to save usage):
one run every Tuesday at 04:00 IST writes **five posts**, that week's **Tuesday, Wednesday, Thursday, Friday and the
next Monday**, each with its image, and emails each one for approval. The approvals run (`runbooks/morning.md`, hourly
05:00–12:00 on Tuesday) reads her replies and **schedules each approved post in Zernio for 08:00 IST on its own day**.
Nothing runs from Wednesday to Monday; Zernio publishes the scheduled posts.

0. **Setup**
   - `cd` to the repo (clone `pearlshweta4u-svg/linkedin-content-engine` if missing), then `git fetch origin main && git rebase FETCH_HEAD`.
   - **Always save to `main`.** Scheduled sessions start on their own `claude/...` branch; the engine's `--git` already pushes to `main` (`HEAD:main`). If you ever push by hand, use `git push origin HEAD:main`, never the session branch.
   - If `config/settings.json` has `"paused": true`, stop.
   - `DATES=$(python3 -m engine batch-slots)` (Tue Wed Thu Fri + next Mon). `python3 -m engine batch-status` shows what exists.
   - **Order: Tuesday first** (it goes live at 08:00 today, so it needs the earliest approval), then Wed, Thu, Fri, Mon.
   - For each `D` in that order, run steps 1–9 below **one post at a time**, committing as you go, so a run that stops
     part-way (usage limit) keeps finished posts. Skip a `D` whose record already has `approval.requested_at`
     (already emailed). A `pending` record with no email sent: run `engine alerts $D`, redo the image (step 7/7b) if it
     flags an old or wrong image, then do step 8. Never rewrite an approved post.
   - Posts written in the same batch count against each other for story, topic and hook repeats (`engine check` sees
     pending posts), so pick five different stories/cases and five different hook styles.
   - Budget: Tuesday's post must be emailed before ~07:00 so she can approve it before 08:00. If time is short, write
     Tuesday's post fully first and leave the rest for the 05:00 approvals run, which finishes any missing posts.

**Update (Shweta, 15 Dec 2026, replying to the scene-photo request): "Use my pictures alone. Scenic pictures are not required."** From the next batch, every day (Thursday and Friday too) uses the `photo` template with her own photos from the album, and the scene look-ahead email in 0b is no longer sent. If she later says otherwise, follow her newer instruction.

0b. **Scene look-ahead (paused 15 Dec 2026, see above)** (Shweta, 10 Nov 2026: "let me know 24 hours before"). After choosing this batch's Thursday and
    Friday scenes, check `engine history` → `scenes_unused_28d`. If fewer than 2 unused scenes will be left for **next**
    week's Thursday/Friday, email both addresses in this run:
    - subject `[LinkedIn] Need more scene photos for Thursday/Friday`;
    - say what kind of people-free scene would fit (e.g. "a glass of water on a table", "morning walk path", "kitchen spices"), and how many.
    She'll send photos before next Tuesday; save them to `content/photos/scenes/` and add a row to its README.

**Per post (steps 1–9), for each D:**

1. **Context**
   - Read `knowledge/` (all files) and the category for D. **From the 5 Jan 2027 batch (Shweta, 30 Dec 2026): Mon `client_story`, Tue `personal_story`, Wed `client_takeaways`, Thu `trending`, Fri `myth_busting`** (`python3 -m engine new $D` sets it). The day rules in step 2a below replace the older Mon–Fri rules in step 2 wherever they differ.
   - Run `python3 -m engine history`. Also read `published_before_engine` (her own earlier LinkedIn posts, from `history/posts.json`): don't repeat a topic or story she posted in the last 6 weeks, and treat her top performers as signals of what resonates. Respect `stories_on_cooldown`, `topics_on_cooldown` and `pillars_last_5`, prefer `pillars_missing_last_28d`, avoid the hook shapes in `recent_hooks`, and rotate `formats_last_8`.

1b. **Learn from what performed** (auto-improve, Shweta, 20 Nov 2026). The learning system lives in a separate repo.
   - If `/home/user/Linkedin-auto-improve` is missing, attach GitHub repo `pearlshweta4u-svg/Linkedin-auto-improve` (push access) with the add_repo tool and clone it there; otherwise `git -C /home/user/Linkedin-auto-improve pull --rebase origin main`.
   - `cd /home/user/Linkedin-auto-improve && python3 -m autoimprove refresh --git` (fresh impressions and comments for the last 30 days, re-ranks the top 10, rewrites `insights/PLAYBOOK.md`, pushes to its `main`).
   - `python3 -m autoimprove brief $D`, then read `insights/PLAYBOOK.md` and `insights/LEARNINGS.md`.
   - Use the reference posts to choose the hook shape, opening, structure, memorable line and image text for today's post. **Learn the shape, never the content**: every rule in CLAUDE.md, the cool-downs and this runbook still win, and no text is copied from a past post.
   - If the repo or Zernio is unavailable, carry on without it and add one line to the approval email: "Auto-improve skipped: <reason>".

2. **Pick the topic**
   **Weekly mix (15 Dec 2026 review):** her all-time top 10 are all personal or family stories told through one moment;
   list-like posts, lab-report client posts and research-first Friday posts scored lowest (median score 8 on Fridays).
   So every day leads with a person and a moment, and the information comes second. Details per day below.
   - Mon: one story from `story-bank-personal.md` that isn't on cool-down. Use only its verified facts. Put any missing detail into `questions_for_shweta`.
     Prefer family and life-turning stories with **one vivid moment** (a place, a time, words someone said); work and founder stories at most 1 in 4 Mondays.
     The hook opens inside that moment (`story_drop_in`, or a line someone actually said, if the story bank records it). No question or general-statement openers on Mondays.
   - Tue: one case from `case-bank-clients.md`. Respect its confounders and caveats. Fathom (if the connector works) may add verbatim phrasing; anonymize it.
     **Tell it as a story about a woman, not a lab report:** one turning moment, at most one lab value in the whole post, the result told as what changed in her life (what she could do again, how she felt), then one memorable line. A test result can be part of the story but never the hook.
   - Wed: one concept from `beliefs-and-methodology.md` / the pillars, **explained through a client example** from `case-bank-clients.md` (anonymized, verified facts only; put its id in `story_ids`). The idea leads; the client example shows it in real life. Research any factual claim. (Shweta, 18 Nov 2026.) A case used as a Wed/Thu example rests 14 days (`example_cooldown_days`); a full Tuesday story still rests 56.
   - Thu: **use the `deep-research` skill** (anthropic-skills:deep-research). Find a development from the last 7–30 days relevant to her pillars (a new study, guideline, Indian health news). Pick a save-worthy format (checklist, step-by-step, mistakes).
     **In the post (Shweta, 18 Nov 2026): no exact numbers, no links, no study or journal names.** Say what the research means in plain words ("most women", "in your forties", "newer guidance says") and relate it to a client problem or her own story (add the C/P id to `story_ids`). The research goes in `sources` and the approval email only. List numbering (1. 2. 3.) is fine. `engine check` blocks digits, links and citation phrases on Thursdays.
   - Fri: **story first (15 Dec 2026).** First choose a free personal story (P) or client case (C), then the general-health topic it naturally raises (see the Friday pool), then **use the `deep-research` skill** on that topic. Post order: two or three lines of the story (a moment), what the evidence says in plain words, one practical step, then a question about the reader's own life. `story_ids` is required on Fridays (`engine check` blocks without it). If no story fits a well-sourced topic, change the topic, not the facts. State evidence strength honestly, in words.
     **Same rule as Thursday (Shweta, 20 Nov 2026): no exact numbers, no links, no study or journal names in the post.** Say what the evidence means in plain words and relate it to a client problem or her own story (C/P id in `story_ids`). Sources stay in `sources` and the approval email. `engine check` blocks digits, links and citation phrases on Fridays too.
   - If research doesn't support the planned angle, change the angle. Never stretch the evidence.

2a. **Day rules from the 5 Jan 2027 batch (Shweta, 30 Dec 2026).** These win over the older day rules above.
   - **Mon `client_story`: one client's exact problem and the solution, as a story.** Pick a case from `case-bank-clients.md`
     that isn't on cool-down. Name her real problem plainly (the symptoms and what life was like, plus the one or two verified
     lab values that defined it, if any), then exactly what was done, in order, and what changed. STAR + lesson
     (`story_structure`). Respect the confidentiality rules and the case's confounders (medication started at the same time,
     doctor-led decisions). Still a story about a woman, not a lab report: the hook is a moment or her words, not a number.
     CTA template B or A as before.
   - **Tue `personal_story`: Shweta's past, present or future plans.** One story from `story-bank-personal.md`, story arc.
     Past: life and career stories. Present: what she is doing now (training, building the team, the course). Future:
     only plans she has stated (the story bank or her own words in a conversation or email), never invented goals or dates.
     Open inside one moment. No CTA. Ask for missing detail in `questions_for_shweta`.
   - **Wed `client_takeaways`: something to save, from her client work.** A checklist, steps, mistakes she sees again and
     again, or "what I check first". Each point should come from what happened with real clients (one or more cases; all
     C ids in `story_ids`, BLOCK without). Anonymised, no names, no single client's result presented as typical. Research any
     general factual claim. List format is fine (longer word limit). No CTA.
   - **Thu `trending`: what trended in fitness/health in the previous week.** Use the `deep-research` skill (and Composio
     news/web search) for the 7–10 days before the batch Tuesday: fitness and wellness news, viral social trends, new
     products or programmes, big announcements. Pick one that matters to her audience (women in their 30s–50s, hormones,
     strength, weight). Fill `trend` (what it is and where it was seen) and give each source a `published` date; `engine
     check` blocks unless a source is from that window. Her take: what's useful, what's hype, what to do instead, tied to a
     client problem or her story where one fits. Plain words: no exact numbers, links or study names in the post.
     If nothing relevant trended, choose the most relevant thing from those days and say so in the approval email.
   - **Fri `myth_busting`: one myth, broken with a bold claim that is true.** Pick a myth her audience believes (fitness,
     food, hormones, weight, women's health). Fill `myth`, `truth` and `evidence_strength`. The claim can be blunt and
     controversial, but only on strong evidence (`strong`, `well_established` or `guideline`; BLOCK otherwise). If the
     evidence is mixed, soften the claim or pick another myth. Hook style usually `contrarian`. Never bold about medication,
     dosing or cures: health-claim rules and the medical red flags still apply. Plain words, no numbers, links or study
     names; tie it to a client or her own story where one fits. CTA template A (D in the last batch of a month, as before).

3. **Create the record**
   - Run `python3 -m engine new $D`.
   - Fill in `pillar` (one of the keys in `engine/__main__.py` PILLARS), `topic`, `angle`, `format`, `story_ids`, `sources` (`{title, url, publisher, published, accessed, claim}`), `claims_checked`, and `questions_for_shweta`.
   - Also fill `learning` (from step 1b): `{"references": [<post ids from the brief>], "reused": "<what shape you took from them>", "improved": "<what you are doing better>"}`. The auto-improve refresh reads it to check whether the playbook is helping. Put the same two lines at the end of the approval email under "What this post learned from".

4. **Draft** following `knowledge/voice-and-style.md`. Write it to `draft`.
   - Hook first: write 3 opening options per the Hooks section, pick the most curiosity-driving one that is fully supported by the post's facts, and set `hook_style` (rotate; check `engine history` → recent_hooks).
   - Mon/Tue: first fill `story_structure` (client story STAR: situation, task, action, result, lesson; personal story arc: moment, struggle, action, change, lesson; from 5 Jan 2027 the client story is Monday and the personal story Tuesday), one or two lines per beat from verified facts only, then write the post in that order. Keep it plain: max 4 medical terms, max 3 numbers.
   - Client story (Monday from 5 Jan 2027): also check the client's recent Fathom calls (Composio tools `FATHOM_LIST_MEETINGS`, `FATHOM_GET_RECORDING_SUMMARY`, `FATHOM_GET_RECORDING_TRANSCRIPT`) for fresh, verified details and her own phrasing. Anonymize everything.

4b. **Call to action** (Shweta's templates, 15 Dec 2026; read `knowledge/cta.md`):
   - Client story (Monday from 5 Jan 2027, Tuesday before): template B if the client's change came from reading her report and fixing things in order; otherwise A.
   - Friday (myth busting from 5 Jan 2027): template A. In the last batch of a month, D only if Shweta has confirmed in writing that spots are left this month (put her words and date in `cta.spots_confirmed`).
   - Personal story (Tuesday from 5 Jan 2027), Wednesday, Thursday: no CTA (`cta: null`). At most 2 per batch.
   - Add the template after the post's closing question, before the hashtags, separated by a blank line, in Shweta's exact wording with the link line changed to "(link in the first comment)". Never put the link or a "comment KEYWORD" ask in the post.
   - Set `cta = {"template": "A"|"B"|"D", "first_comment": <config/settings.json → cta.first_comment>, "spots_confirmed": null}`. Zernio posts the first comment when the post goes live.
   - Count the CTA in the word limit. If the post goes over, shorten the post, not her CTA.

5. **Humanize (mandatory)**
   - Apply the Humanizer skill to the draft. Write the result to `final`.
   - Leave the CTA block (her own wording) as it is.
   - Then check `final` against `draft` line by line. Any fact, number, name or claim that is new in `final` is an error: remove it.
   - Set `humanizer = {"applied": true, "at": <now>, "version": "3.1.0", "changes_summary": "<the 2-4 main patterns removed>"}`.

6. **Quality gate**
   - Run `python3 -m engine check $D`.
   - Fix every `BLOCK` (re-apply the Humanizer to the changed passage) and re-run. Up to 3 rounds.
   - If it still fails, email Shweta "No post ready for <D>: <issues>" and stop. A missed day is better than a weak post.

7. **Image** (`images_enabled` is true). Write `image_spec` into the record, then run `python3 -m engine image $D`:
   - **New photos first (Shweta, 31 Dec 2026: "Use these images"):** pick from `content/photos/new-*.jpg` (see `content/photos/NEW_PHOTOS.md` for what each shows and the husband-photo rule) before going to the album below.
   - **Mon/Tue/Wed: use her real photo** (her best past posts are real photos) with the `photo` template:
     1. Fetch the album in `config/settings.json` → `photos.album_url`: the page lists `lh3.googleusercontent.com/pw/...` URLs. Download small previews (`=w400-h400`) to the scratchpad and look at them.
     2. Pick a photo that fits the post's mood. Never a video (play icon), never alcohol branding, and none in `engine history` → `photos_used_last_28d`.
     3. Download the chosen photo at `=w2000` to `content/photos/album-<n>.jpg`.
     4. `image_spec`: `{"template":"photo","photo":"content/photos/album-<n>.jpg","eyebrow" (1–3 words),"title" (serif headline that raises the question, ≤60 chars),"subtitle" (optional italic tease, ≤45 chars),"photo_right" (px; move until her face is clear of the cream panel, typically -200 to -350),"photo_scale" (~1.1–1.2),"alt"}`.
        **Less text, no answers** (Shweta, 10 Nov 2026): no list items, at most 18 words in total. The image creates curiosity; the solution stays in the post. Good: "Normal report. Still exhausted?" Bad: anything that lists the steps.
     5. Check that her face isn't under the cream panel and that the phone preview is readable.
   - *Superseded 15 Dec 2026 (Shweta: "Use my pictures alone. Scenic pictures are not required."): Thursday and Friday now use her own photos like the other days. Old rule kept for reference:* **Thursday and Friday: no photos of Shweta or other people** (Shweta, 10 Nov 2026). Use the `scene` template with a photo from `content/photos/scenes/` (see its README for the mood of each):
     `{"template":"scene","photo":"content/photos/scenes/<file>.jpg","focus":"<css position, e.g. 40% center>","text_position":"top|bottom","eyebrow","title" (≤60),"subtitle" (≤45),"alt"}`, with no list items and at most 18 words. Look at the render: the text must sit on the darker part and stay readable on a phone.
   - Fallback designed cards only when no photo or scene fits (Thu/Fri, or when no suitable photo): Mon/Tue `story` (a headline echoing the hook plus a one-line takeaway), Wed `steps` (2–4 short steps), Thu `checklist` (portrait 1080×1350, up to 7 one-line items of ≤45 characters), Fri `story` (a headline and one plain line; no numbers, since 20 Nov 2026). Cards are square 1080×1080 so they're readable on phones.
   - Check mobile legibility: `python3 -c "from engine import images; images.phone_preview('content/images/<id>.png','/tmp/p.png')"` and look at /tmp/p.png (360px wide = a phone feed). Body text must be easy to read there.
   - The image must only contain words and numbers that are already in the post or its sources. It must add structure (steps, a checklist, a key number), not repeat the first line. Always set `alt`.
   - If the command says the text doesn't fit, shorten the copy and re-run. Never accept a clipped image.
   - Look at the PNG (Read tool) before emailing. Check the layout, that nothing is cut off, and that it's readable at phone size.
   - Output: `content/images/<post-id>.png` (2× resolution).
   - **Copy to Google Drive** (Shweta's local folder via Drive for desktop):
     1. Push the image.
     2. Run `python3 -m engine image-url $D --git` to get a public URL.
     3. Call Composio `GOOGLEDRIVE_UPLOAD_FROM_URL` with `source_url` = that URL, `name` = `<post-id>.png`, `mime_type` image/png, and `parent_folder_id` = `google_drive.images_folder_id` from config/settings.json.
     4. Run `python3 -m engine mark-drive $D <drive file id> --git`.
     5. If the image is re-rendered later (record already has `drive_file_id`): upload the new file, then move the old one to Drive trash with Composio `GOOGLEDRIVE_TRASH_FILE` (`file_id` = the old `drive_file_id`), then `mark-drive` the new id.
     6. If Composio is unavailable, skip this step; the image is still in the repo, and say so in the approval email.

7b. **Verification test:** `python3 -m engine validate $D --git`, a Zernio dry-run of text and image. If invalid, fix the issue (text length, image format) and re-run; the result goes in the approval email. The Zernio MCP tool `validate_post` (connector "zernio") gives the same check interactively.

8. **Approval email** (Gmail tool, from trainwithshweta@gmail.com):
   - To both addresses in `notify_emails`.
   - Subject: `[LinkedIn] Approve: <Weekday> <D>: <topic>`
   - Body: the output of `python3 -m engine email-body $D`. If it starts with an **ALERT** block, keep it at the top and add ` (⚠ check image)` to the subject.
   - The body already links the image on GitHub (push the image before sending so the link works). Don't attach the PNG: encoded images are too large to pass through the mail tool.
   - In auto mode, use the subject `[LinkedIn] Scheduled: …` and add "Reply SKIP to stop it".

9. Run `python3 -m engine mark $D approval-requested --message-id <id returned by send_message> --git`. This commits the record and pushes. Confirm the push succeeded. Then go to the next D.

10. **After the last post**: email nothing else. The approvals run sends one short reminder at 07:00 listing what is still waiting.
