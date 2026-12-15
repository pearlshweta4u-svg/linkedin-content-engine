# Runbook: Tuesday approvals and scheduling (hourly 05:00–12:00 IST, Tuesday only)

Since 2 Dec 2026 the engine runs only on Tuesday (Shweta: "nothing should run after Tuesday", to save usage).
The 04:00 batch run (`runbooks/generate.md`) writes and emails five posts: this week's Tue, Wed, Thu, Fri and next Mon.
This runbook runs every hour from 05:00 to 12:00 on Tuesday. It reads her replies and **schedules every approved post
in Zernio for 08:00 IST on its own day**, so Zernio publishes them later in the week with no Claude run.
It is safe to run any number of times.

0. Clone or pull the repo (see `generate.md` step 0; pull from and push to `main` only). `TZ=Asia/Kolkata date`.
   `python3 -m engine batch-status` lists the five dates, whether each post exists, its email, approval and schedule.

0a. **Last week's scheduled posts**: `python3 -m engine sync-scheduled --git` records which of last week's scheduled
    posts went live (URN and URL), failed or were cancelled. Mention any `failed` in the weekly summary (step 7).

0b. **Unfinished batch**: if a batch date has no record, or a record that is `pending` with `approval.requested_at` empty,
    the 04:00 run didn't finish (usage limit, crash). Finish it now with `generate.md` steps 1–9 for those dates
    (Tuesday's first). Add ` (⚠ late)` to the subject of any email sent after 05:00.
    **If `approval.requested_at` is set, the email WAS sent: never resend it**, even if a Gmail search can't find it.
    Gmail sometimes hides sent messages from the connector (20 Nov 2026: a mental-health post's approval email and
    reminder were sent, then became invisible to search and `get_thread`, and a run wrongly resent it). The Gmail send
    result (`approval.message_id`) is the proof; trust the record, not the search.

1. **Read her replies**, for every batch post that is `pending`:
   - Gmail search: `subject:"[LinkedIn]" subject:<D> (from:trainwithshweta@gmail.com OR from:pearl.shweta4u@gmail.com) newer_than:3d`, one search per date. A reply in that post's approval thread **or** the reminder thread counts (the reminder lists all dates: a reply there must name the day, e.g. "APPROVE Wed, Thu" or "APPROVE ALL"; "APPROVE ALL" approves every pending post in the batch).
   - Open the thread with `get_thread` and take the **newest reply written by Shweta** (skip the system's own emails, whose body starts with "LinkedIn post for").
   - Ignore replies from any other sender. Only accept a reply sent **after** that post's `approval.requested_at`. If a post has a "(revised)" thread, use that thread only.
   - Save the reply body to a temp file and run `python3 -m engine decide $D --reply-file <file> --reply-at <reply's sent time, ISO with +05:30> --git`.
   - **One reply for the whole batch** (15 Dec 2026): `decide` itself recognises `APPROVE ALL`, `APPROVE ALL EXCEPT Fri`, `APPROVE Wed, Thu`, `SKIP Fri` (several lines allowed) in **any** batch thread, and applies it to every post in that post's batch. Its result is `{"decision": "batch", "applied": [...], "unchanged": [...], "unschedule": [...]}`. It approves only `pending` posts that were emailed before the reply. For each date in `unschedule`, run `python3 -m engine unschedule <date> --git`. Once a batch reply has been applied, don't process older replies for those posts. (For a reply in a thread that isn't a post's own thread, `python3 -m engine decide-batch --reply-file <file> --reply-at <time> --git` does the same for this week's batch.)
   - A batch command that names something other than days (e.g. "approve all except the gut one") comes back `unclear`: ask her to name the days.
   - Result `unclear`: reply in the thread: "I couldn't tell if that's an approval. Reply APPROVE, SKIP, or APPROVE WITH EDIT + the full text." Don't schedule.
   - Result `edit`: apply her changes to `final`, re-apply the Humanizer to the changed parts (her own wording stays as she wrote it), set `humanizer.applied` true, run `engine check`, re-validate, and send a fresh approval email (same subject + " (revised)").
   - `SKIP` for a post already scheduled: `python3 -m engine unschedule $D --git` (deletes it in Zernio before it goes out).

2. **Schedule what's approved**, for every batch post that is `approved` and not yet `scheduled`/`published`:
   - `python3 -m engine validate $D --git` (Zernio dry-run; must say `"valid": true`), then `python3 -m engine schedule $D --git`.
   - A future slot is scheduled in Zernio for 08:00 IST that day, with the fixed idempotency key (safe to repeat).
   - Tuesday's own post approved **after 08:00**: `schedule` publishes it at once (same window and expiry rules as before: after 12:00 it is skipped).
   - Results: `scheduled` / `already_scheduled` / `published` → fine; `auth_failed` → email "LinkedIn connection expired. Reconnect LinkedIn in Zernio (Accounts → Reconnect)"; `needs_check` → email urgently "Check Zernio's scheduled posts for <D>; it may or may not be scheduled"; `validation_required` → validate again, email the errors if still invalid; `quality_failed` → email the message.

3. **07:00 run only: one reminder** if any batch post is still `pending` and no reminder was sent (`approval.reminder_sent_at` empty on those posts):
   - Send a **short new email** (not a reply) to both addresses. Subject `[LinkedIn] Reminder: posts waiting for approval (Tuesday <date>)`. Body: one line per pending post, "<Weekday> <date>: waiting", then "Reply APPROVE or SKIP to each post's email, or reply here with e.g. APPROVE ALL or APPROVE Wed, Thu. Approvals close at 12:00 today. Tuesday's own post goes live at 08:00 only if approved by then." Plus the GitHub image links.
   - **No post text and no health wording**, so the tools can still read her reply even if Gmail hides the approval emails. If `engine alerts $D` lists anything for a post, put those lines under its date.
   - Then `python3 -m engine mark $D reminded --message-id <id from send_message> --git` for each pending D.

4. **11:00 run only: last call** if anything is still pending: a short new email "Last call: <dates> will be skipped at 12:00 unless approved."

4b. **10:00 and 11:00 runs only: reply drafts for Tuesday's comments** (15 Dec 2026, review item C, option 3: replies in the first hours lift comments and reach, and she had replied to 1 comment in 30 days). Only if today's Tuesday post is `published`:
   - `python3 -m engine comments <Tuesday date> --new-only` (read-only Zernio call). It lists reader comments she hasn't answered and that weren't in an earlier digest. If `count` is 0, do nothing.
   - Draft one reply per comment in her voice (`knowledge/voice-and-style.md`): 1–3 short sentences, warm and specific to what they wrote, first name if given. Ask a follow-up question when it fits (it keeps the conversation going). A 1–2-word comment ("Loved it") gets a short thank-you.
   - Same rules as posts: no invented facts, stories or numbers, no medical advice to an individual, no dosing, never discourage medication. A comment asking for personal health advice: draft "Happy to talk about this. Could you send me a DM?" and nothing more. If the headline shows a clinician adding a caution, thank them and agree with the safety point. No selling, no links.
   - Run each draft through the Humanizer.
   - Email both addresses (new email, from trainwithshweta@gmail.com), subject `[LinkedIn] Reply drafts for today's comments (<n>)`. Body: the post URL, then for each comment `<first name>: "<comment>"` and below it `Suggested reply: <draft>`. Close with: "Copy the ones you like into LinkedIn yourself. Replying in the first few hours helps the post most." Don't reply on LinkedIn or through Zernio yourself.
   - `python3 -m engine mark-comments <Tuesday date> --ids <the comment ids> --message-id <id from send_message> --git` (the 11:00 run then sends only newer comments).
   - Commenter names go only in the email, never in a file or commit.

5. Composio is the text-only fallback publisher and can't schedule: if `publisher` isn't `zernio`, email Shweta that this week's posts can't be scheduled ahead and stop.

6. **12:00 run only**: `python3 -m engine expire-batch --git` (every batch post still not approved is skipped for good), then `python3 -m engine fetch-analytics --git` (impressions, reach, reactions, comments, shares, saves for posts from the last 30 days, via Zernio).
   Then refresh the auto-improve store (separate repo; attach `pearlshweta4u-svg/Linkedin-auto-improve` with add_repo and clone it to `/home/user/Linkedin-auto-improve` if missing): `cd /home/user/Linkedin-auto-improve && git pull --rebase origin main && python3 -m autoimprove refresh --git`. Then `python3 -m autoimprove review --git` (writes `insights/REVIEW.md`: last 30 days vs the 30 before, by category, image and hook, with flags) and `python3 -m autoimprove review --email` (the short lines for step 7).
   Every Tuesday, also reread `insights/REVIEW.md`, `insights/PLAYBOOK.md` and the reader comments in `data/posts/`, update `insights/LEARNINGS.md` with anything new (tie each lesson to the posts that show it; call small samples hypotheses; keep it short), then `python3 -m autoimprove playbook --git`. If REVIEW.md flags posts written without the playbook, say so in the summary email: the batch run couldn't attach the auto-improve repo. If this step fails, note it in the weekly summary email; it never blocks publishing.


7. **12:00 run only: weekly summary email** to both addresses, subject `[LinkedIn] This week's posts (Tuesday <date>)`: one line per batch post with its state (live + URL / scheduled for <day> 08:00 / skipped), plus last week's results from step 0a, plus the 3–5 line "How the last 30 days went" from step 6 (`autoimprove review`). If `engine history` → `stories_on_cooldown` leaves fewer than 2 client cases (C) free for next week, add one line asking Shweta for new client stories (any recent client win she's happy to share anonymously). This is the only "posted" email now; Zernio publishes the rest without a run.

8. Never edit `publish_status` by hand, and never call LinkedIn directly. Never call Zernio's post endpoints except through `engine schedule`, `engine publish` or `engine unschedule`.
