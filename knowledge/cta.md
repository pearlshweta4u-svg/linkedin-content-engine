# Call to action (CTA)

Goal (Shweta, 20 Nov 2026): **bring in clients.** Her old "comment MYSTORY / belly / cycle" keyword CTAs brought
comments but no clients. Templates below are **Shweta's own wording** (sent 15 Dec 2026). Keep her wording; the
Humanizer leaves these lines alone except for the link line described below.

## Rules (enforced by `engine check` where marked)
- **Weekly sequence from 5 Jan 2027:** the client story moves to Monday and the personal story to Tuesday; Friday is
  myth busting. The templates follow the category: client story → B (or A), Friday → A (D as below), **no CTA on the
  personal story (now Tuesday), Wednesday or Thursday** (BLOCK on the personal story).
- **Where (Nov–Dec 2026):** Tuesday client story → template B. Friday (story-first) → template A. Last batch of a month → template D
  may replace A on Friday, **only if Shweta has confirmed in writing that spots are left this month** (set
  `cta.spots_confirmed` with her words and the date). **No CTA on Monday, Wednesday or Thursday** (BLOCK on Monday).
  At most 2 CTA posts per Tuesday batch (BLOCK).
- **Never a link in the post** (BLOCK): LinkedIn shows posts with links to fewer people. The link goes in the
  **first comment**, which Zernio posts the moment the post goes live (`cta.first_comment`, must contain the link,
  BLOCK). In the post, the link line becomes "… (link in the first comment)".
- **No comment-keyword CTA** ("comment REPORT") unless `config/settings.json` → `cta.keyword_cta` is true (BLOCK).
  Template C is kept for reference only: it brought no clients before, LinkedIn demotes posts that ask for comments
  to get something, and it needs Shweta to DM every commenter by hand.
- Separate the CTA from the post with a blank line. Keep the post's own question; the CTA goes after it, before the hashtags.
- Prices never appear. Health claims rules still apply (no guaranteed results).
- The record gets `cta`: `{"template": "A"|"B"|"D", "first_comment": "...", "spots_confirmed": null}`. A post
  without a CTA has `cta: null`. The approval email shows the CTA and the first comment.

Link: `https://trainwithshweta.in/start` (30-minute call). First comment for every template:
> Book a 30-minute call with me here: https://trainwithshweta.in/start

## Templates

**A. Short and direct (fits any post; used on Fridays)**
> I work 1:1 with women who are tired of bad blood reports and no answers. My Report to Results System decodes your
> report, fixes what's underneath (gut, sleep, nutrients) and retests every 2 months, so you see the change on paper.
>
> I take only 10 new clients a month. Book a 30-minute call with me (link in the first comment).

**B. After a client story (Tuesdays)**
> Those results didn't come from a new diet. They came from reading her blood report properly and fixing things in
> the right order.
>
> If your reports keep getting worse despite doing "everything right", let's look at yours together. Book a
> 30-minute call (link in the first comment).

Use B only when the story really fits it: the client's change came from reading her report and fixing things in
order, and the post shows that. If the story's result wasn't a report-driven change, use A instead.

**C. Comment keyword (OFF; see rules)**
> Over the last 5 years I've coached 567 women through thyroid, PCOS, perimenopause and prediabetes, one blood report
> at a time.
>
> If you want to know what your report is really saying, comment "REPORT" and I'll send you the link to book a call with me.

**D. Spots this month (last batch of a month, only with Shweta's confirmation)**
> My 4-month 1:1 programme gets you weekly calls with me, WhatsApp support Monday to Saturday, and a retest every 2
> months to track real progress.
>
> I open only 10 spots a month, and only few are left for this month. If you've been waiting for the right time,
> book your call (link in the first comment).

## Facts these templates state (Shweta, 15 Dec 2026)
Report to Results System; 1:1; 4-month programme; weekly calls with her; WhatsApp support Monday to Saturday; retest
every 2 months; 10 new clients a month; 30-minute call at trainwithshweta.in/start; 567 women coached over 5 years.
These replace the older notes in `profile.md` (6-month programme, retest at month 3).

## Measuring it
`autoimprove review` compares posts with and without a CTA. The real measure is clients: the Sales Master Tracker's
lead source should say "LinkedIn" for people who came from here (asked on each discovery call).
