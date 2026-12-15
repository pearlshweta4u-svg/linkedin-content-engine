"""CLI: python -m engine <command> ...   (run from the repo root)"""
from __future__ import annotations

import argparse
from pathlib import Path
import json
import sys
from collections import Counter
from datetime import date, datetime, timedelta

from . import approval, gitsync, publisher, quality, schedule, store
from .config import CATEGORY_BY_WEEKDAY, POSTS_DIR, ROOT as ROOT_PATH, load_settings, now_ist, save_settings
from .linkedin import Client

PILLARS = ["thyroid_hashimotos", "pcos_insulin", "perimenopause", "gut", "iron_b12_vitd",
           "strength_fatloss", "sleep_stress", "mental_emotional", "self_advocacy", "founder_life"]


def _date(s: str) -> date:
    if s == "today":
        return now_ist().date()
    if s == "tomorrow":
        return now_ist().date() + timedelta(days=1)
    if s == "next":
        return schedule.next_publish_day(now_ist().date(), load_settings())
    return date.fromisoformat(s)


def _git_persist(enabled: bool):
    def persist(rec: dict, msg: str) -> None:
        p = store.save(rec)
        if enabled:
            gitsync.commit_and_push(msg, [str(p.relative_to(p.parents[2]))])
    return persist


def _print(obj) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False))


def cmd_new(a):
    s = load_settings()
    d = _date(a.date)
    if not schedule.is_publish_day(d, s):
        sys.exit(f"{d} is not a publishing day")
    if store.load(schedule.post_id_for(d)):
        sys.exit(f"record for {d} already exists (duplicate prevention); edit it instead")
    rec = store.new_record(d, s)
    print(store.save(rec))


def cmd_check(a):
    s = load_settings()
    rec = store.load(schedule.post_id_for(_date(a.date))) or sys.exit("no record")
    issues = quality.check(rec, s, store.all_records())
    ok = quality.passed(issues)
    rec["quality"] = {"passed": ok, "issues": issues, "checked_at": now_ist().isoformat(timespec="seconds")}
    rec["hook"] = quality.first_line(rec.get("final") or "")
    if ok and rec["approval_status"] == "draft":
        rec["approval_status"] = "pending"
        store.log_event(rec, "ready_for_approval")
    store.save(rec)
    _print({"passed": ok, "issues": issues, "approval_status": rec["approval_status"]})
    sys.exit(0 if ok else 1)


def cmd_email_body(a):
    rec = store.load(schedule.post_id_for(_date(a.date))) or sys.exit("no record")
    s = load_settings()
    from . import alerts
    if getattr(a, "deadline", None):
        deadline = a.deadline
    else:  # Tuesday batch (2 Dec 2026): approvals close Tuesday 12:00 IST; next Monday belongs to the batch before it
        d = _date(rec["date"])
        tue = d - timedelta(days=(d.weekday() - 1) % 7)
        deadline = f"12:00 IST on Tuesday {tue.isoformat()}"
    lines = []
    al = alerts.pre_approval_alerts(rec, s)
    if al:
        lines += ["!" * 60, "ALERT: PLEASE CHECK BEFORE APPROVING"] + [f"  * {x}" for x in al] + ["!" * 60, ""]
    lines += [
        f"LinkedIn post for {rec['weekday']} {rec['date']}, 08:00 IST",
        f"Category: {rec['category']}   Pillar: {rec['pillar']}   Topic: {rec['topic']}",
        "",
        "Reply with ONE of these as the first line:",
        "  APPROVE                (publish as written)",
        "  APPROVE WITH EDIT      (then paste your full edited post below; published as you wrote it)",
        "  EDIT                   (then paste the full post or describe changes; I'll revise and re-send)",
        "  SKIP                   (no post in this slot)",
        "  APPROVE ALL            (approves every post in this week's batch with one reply; also works:",
        "                          APPROVE ALL EXCEPT Fri  /  APPROVE Wed, Thu  /  SKIP Fri)",
        f"Approve by {deadline}. Once approved it is scheduled to go live at 08:00 IST on {rec['weekday']} {rec['date']};",
        "if it isn't approved by then, it is skipped.",
        "", "=" * 60, "", rec["final"], "", "=" * 60, "",
    ]
    if rec.get("cta"):
        lines += [f"Call to action: template {rec['cta'].get('template')} (knowledge/cta.md).",
                  f"First comment, posted automatically when the post goes live: {rec['cta'].get('first_comment')}", ""]
    if rec.get("image_path"):
        lines.append(f"Image: {rec['image_path']}")
        if rec.get("drive_file_id"):
            lines.append(f"  Google Drive: https://drive.google.com/file/d/{rec['drive_file_id']}/view")
        lines.append(f"  GitHub: https://github.com/pearlshweta4u-svg/linkedin-content-engine/blob/main/{rec['image_path']}")
        lines.append(f"  Alt text: {rec.get('image_alt')}")
    if rec.get("story_ids"):
        lines.append("Story/case refs: " + ", ".join(rec["story_ids"]))
    if rec.get("sources"):
        lines.append("Sources:")
        lines += [f"  - {x.get('title')}: {x.get('url')}" for x in rec["sources"]]
    if rec.get("questions_for_shweta"):
        lines.append("Please check:")
        lines += [f"  - {q}" for q in rec["questions_for_shweta"]]
    warns = [i for i in rec["quality"].get("issues", []) if i.startswith("WARN")]
    if warns:
        lines.append("Quality notes: " + "; ".join(warns))
    lines.append(f"\nPost ID: {rec['post_id']}")
    print("\n".join(lines))


def cmd_alerts(a):
    from . import alerts
    rec = store.load(schedule.post_id_for(_date(a.date))) or sys.exit("no record")
    al = alerts.pre_approval_alerts(rec, load_settings())
    print(json.dumps({"post_id": rec["post_id"], "alerts": al}, indent=1, ensure_ascii=False))


def _batch_dates(a) -> list[date]:
    if getattr(a, "dates", None):
        return [_date(x) for x in a.dates]
    t = _date(a.tuesday) if getattr(a, "tuesday", None) else schedule.batch_tuesday(now_ist().date())
    return schedule.batch_slots(t)


def cmd_batch_slots(a):
    print(" ".join(d.isoformat() for d in _batch_dates(a)))


def cmd_batch_status(a):
    rows = []
    for d in _batch_dates(a):
        rec = store.load(schedule.post_id_for(d))
        if rec is None:
            rows.append({"date": d.isoformat(), "record": False})
            continue
        rows.append({"date": d.isoformat(), "post_id": rec["post_id"], "topic": rec.get("topic"),
                     "approval": rec["approval_status"], "publish": rec["publish_status"],
                     "email_sent": bool(rec["approval"].get("requested_at")),
                     "scheduled_for": (rec.get("zernio") or {}).get("scheduled_for")})
    _print(rows)


def cmd_schedule(a):
    s = load_settings()
    now = datetime.fromisoformat(a.now) if a.now else now_ist()
    if a.git and not a.dry_run:
        gitsync.pull()
    res = publisher.schedule_run(_date(a.date), now, s, persist=_git_persist(a.git and not a.dry_run), dry_run=a.dry_run)
    _print(res)
    sys.exit(0 if res["result"] in ("scheduled", "already_scheduled", "published", "already_published", "dry_run_ok",
                                    "awaiting_approval", "skipped", "too_early") else 2)


def cmd_sync_scheduled(a):
    if a.git:
        gitsync.pull()
    _print(publisher.sync_scheduled(now_ist(), load_settings(), persist=_git_persist(a.git)))


def cmd_unschedule(a):
    if a.git:
        gitsync.pull()
    _print(publisher.unschedule(_date(a.date), now_ist(), persist=_git_persist(a.git)))


def cmd_expire_batch(a):
    """Tuesday 12:00: every batch post still not approved is skipped for good."""
    out = []
    for d in _batch_dates(a):
        rec = store.load(schedule.post_id_for(d))
        if rec and rec["approval_status"] in ("draft", "pending") and rec["publish_status"] == "not_ready":
            rec["approval_status"] = "skipped"
            rec["publish_status"] = "skipped"
            store.log_event(rec, "expired", detail="not approved by the Tuesday 12:00 IST batch deadline")
            _git_persist(a.git)(rec, f"{rec['post_id']}: skipped (not approved by Tuesday noon)")
            out.append(rec["post_id"])
    _print({"skipped": out})


def cmd_mark(a):
    rec = store.load(schedule.post_id_for(_date(a.date))) or sys.exit("no record")
    ts = now_ist().isoformat(timespec="seconds")
    if a.what == "approval-requested":
        rec["approval"]["requested_at"] = ts
        if a.message_id:
            rec["approval"]["message_id"] = a.message_id
    elif a.what == "reminded":
        rec["approval"]["reminder_sent_at"] = ts
        if a.message_id:
            rec["approval"]["reminder_message_id"] = a.message_id
    # Gmail's send result is the proof of delivery: Gmail can later hide a sent message
    # from the connector (20 Nov 2026), so runs must trust this record, not a search.
    store.log_event(rec, a.what, **({"message_id": a.message_id} if a.message_id else {}))
    _git_persist(a.git)(rec, f"{rec['post_id']}: {a.what}")
    print("ok")


def _batch_tuesday_of(d: date) -> date:
    """The batch a slot belongs to: Tue-Fri -> that week's Tuesday; Monday -> the Tuesday before."""
    return d - timedelta(days=(d.weekday() - 1) % 7)


def _apply_batch(batch: dict, tuesday: date, by: str, git: bool, reply_at: str | None = None) -> dict:
    """Apply an APPROVE ALL / APPROVE Wed, Thu / SKIP Fri reply to every post in one batch.

    Approves only posts that are `pending` (passed the quality gate and were emailed). Never touches a
    published post. A skip of an already-scheduled post is reported in `unschedule` for the run to cancel
    with `engine unschedule`. With reply_at, posts emailed after the reply are left alone."""
    ts = now_ist().isoformat(timespec="seconds")
    out = {"batch": tuesday.isoformat(), "applied": [], "unchanged": [], "unschedule": []}
    for d in schedule.batch_slots(tuesday):
        rec = store.load(schedule.post_id_for(d))
        act = batch["days"].get(d.weekday(), batch["all"])
        if rec is None or act is None:
            continue
        pid = rec["post_id"]
        req = rec["approval"].get("requested_at")
        if rec["publish_status"] == "published":
            out["unchanged"].append({"post_id": pid, "why": "already published"}); continue
        if reply_at and (not req or req > reply_at):
            out["unchanged"].append({"post_id": pid, "why": "emailed after this reply"}); continue
        if act == "approve":
            if rec["approval_status"] != "pending" or not req:
                out["unchanged"].append({"post_id": pid, "why": f"not waiting for approval ({rec['approval_status']})"}); continue
            rec["approval_status"] = "approved"
            if rec["publish_status"] != "failed":
                rec["publish_status"] = "not_ready"
        else:
            if rec["approval_status"] == "skipped":
                out["unchanged"].append({"post_id": pid, "why": "already skipped"}); continue
            if rec["publish_status"] == "scheduled":
                out["unschedule"].append(d.isoformat())
            rec["approval_status"] = "skipped"
            if rec["publish_status"] in ("not_ready", "failed"):
                rec["publish_status"] = "skipped"
        rec["approval"].update(decided_at=ts, decided_by=by, channel="email", note="batch reply")
        store.log_event(rec, f"decision_{act}", by=by, via="batch_reply")
        _git_persist(git)(rec, f"{pid}: {act} (batch reply)")
        out["applied"].append({"post_id": pid, "decision": act})
    return out


def cmd_decide_batch(a):
    body = open(a.reply_file, encoding="utf-8").read() if a.reply_file else sys.stdin.read()
    batch = approval.parse_batch_reply(body)
    if batch is None:
        _print({"decision": "unclear", "applied": False,
                "note": "not a batch reply; use APPROVE ALL, APPROVE ALL EXCEPT Fri, APPROVE Wed, Thu or SKIP Fri"})
        return
    t = _date(a.tuesday) if a.tuesday else schedule.batch_tuesday(now_ist().date())
    _print({"decision": "batch", **_apply_batch(batch, t, a.by, a.git, a.reply_at)})


def cmd_decide(a):
    rec = store.load(schedule.post_id_for(_date(a.date))) or sys.exit("no record")
    body = open(a.reply_file, encoding="utf-8").read() if a.reply_file else sys.stdin.read()
    batch = approval.parse_batch_reply(body)
    if batch is not None:  # "APPROVE ALL" etc. in any post's thread applies to that post's whole batch
        _print({"decision": "batch", **_apply_batch(batch, _batch_tuesday_of(_date(rec["date"])), a.by, a.git,
                                                     getattr(a, "reply_at", None))})
        return
    res = approval.parse_reply(body)
    ts = now_ist().isoformat(timespec="seconds")
    if rec["publish_status"] == "published":
        res["applied"] = False
        res["note"] = "already published; decision ignored"
        _print(res)
        return
    if res["decision"] == "approve":
        if res["text"]:
            rec["final"] = res["text"]
            store.log_event(rec, "replaced_by_shweta")
        rec["approval_status"] = "approved"
        rec["approval"].update(decided_at=ts, decided_by=a.by, channel="email", note=res["note"])
        if rec["publish_status"] == "failed":
            pass  # retry allowed in window
        else:
            rec["publish_status"] = "not_ready"
    elif res["decision"] == "skip":
        rec["approval_status"] = "skipped"
        rec["publish_status"] = "skipped"
        rec["approval"].update(decided_at=ts, decided_by=a.by, channel="email", note=res["note"])
    elif res["decision"] == "edit":
        rec["final"] = res["text"]
        rec["approval_status"] = "draft"   # must be re-humanized lightly, re-checked, re-approved
        rec["humanizer"]["applied"] = False
    store.log_event(rec, f"decision_{res['decision']}", by=a.by)
    _git_persist(a.git)(rec, f"{rec['post_id']}: {res['decision']}")
    res["applied"] = res["decision"] != "unclear"
    _print(res)


def cmd_publish(a):
    s = load_settings()
    d = _date(a.date)
    now = datetime.fromisoformat(a.now) if a.now else now_ist()
    if a.git and not a.dry_run:
        gitsync.pull()
    res = publisher.run(d, now, s, dry_run=a.dry_run, persist=_git_persist(a.git and not a.dry_run),
                        external=(a.via == "composio"))
    warn = publisher.token_warning(s, now.date()) if (a.via == "api" and s.get("publisher", "api") == "api") else None
    if warn:
        res["token_warning"] = warn
    _print(res)
    sys.exit(0 if res["result"] in ("published", "already_published", "dry_run_ok", "too_early", "ready_external",
                                    "awaiting_approval", "weekend", "paused", "skipped") else 2)


def cmd_record(a):
    res = publisher.record_outcome(_date(a.date), now_ist(), a.outcome, urn=a.urn, error=a.error,
                                   persist=_git_persist(a.git))
    _print(res)


def cmd_resolve(a):
    rec = store.load(schedule.post_id_for(_date(a.date))) or sys.exit("no record")
    if a.url:
        urn = a.url.rstrip("/").split("/")[-1]
        rec["linkedin"].update(urn=urn, url=a.url)
        rec["publish_status"] = "published"
        rec["published_at"] = rec["published_at"] or now_ist().isoformat(timespec="seconds")
        store.log_event(rec, "manually_marked_published", url=a.url)
    else:
        if rec["linkedin"].get("urn"):
            sys.exit("record has a LinkedIn URN; refusing to reset (it was published)")
        rec["publish_status"] = "failed"
        store.log_event(rec, "publish_lock_reset_after_manual_check")
    _git_persist(a.git)(rec, f"{rec['post_id']}: manual resolve")
    print(rec["publish_status"])


def cmd_mode(a):
    s = load_settings()
    if a.mode == "auto" and a.confirmation != "SHWETA-CONFIRMED-AUTO":
        sys.exit("Automatic publishing needs Shweta's explicit confirmation: "
                 "--confirmation SHWETA-CONFIRMED-AUTO")
    if a.mode in ("approval", "auto"):
        s["mode"] = a.mode
    elif a.mode == "pause":
        s["paused"] = True
    elif a.mode == "resume":
        s["paused"] = False
    save_settings(s)
    if a.git:
        gitsync.commit_and_push(f"settings: {a.mode}", ["config/settings.json"])
    print(f"mode={s['mode']} paused={s['paused']}")


def cmd_whoami(a):
    s = load_settings()
    info = Client(s["linkedin"]["api_version"]).userinfo()
    urn = f"urn:li:person:{info['sub']}"
    _print({"name": info.get("name"), "person_urn": urn})
    if a.save:
        s["linkedin"]["person_urn"] = urn
        save_settings(s)


def cmd_status(a):
    recs = store.all_records()
    if a.last:
        recs = recs[-a.last:]
    for r in recs:
        print(f"{r['post_id']:<16} {r['category']:<16} appr={r['approval_status']:<9} "
              f"pub={r['publish_status']:<11} {(r['linkedin'] or {}).get('url') or ''}  {r['topic'][:50]}")


def cmd_history(a):
    """Content index for the generator: what's been used and what's missing."""
    s = load_settings()
    recs = [r for r in store.all_records() if r["approval_status"] in ("approved", "pending")
            or r["publish_status"] == "published"]
    recs.sort(key=lambda r: r["date"])
    today = now_ist().date()
    q = s["quality"]
    pillar_counts = Counter(r.get("pillar") for r in recs if date.fromisoformat(r["date"]) >= today - timedelta(days=28))
    out = {
        "recent_hooks": [{"post_id": r["post_id"], "hook": r.get("hook") or quality.first_line(r.get("final", "")),
                          "shape": quality.hook_shape(r.get("final", ""))} for r in recs[-q["hook_lookback_posts"]:]],
        "stories_on_cooldown": sorted({sid for r in recs for sid in r.get("story_ids", [])
                                       if date.fromisoformat(r["date"]) >= today - timedelta(days=q["story_cooldown_days"])}),
        "topics_on_cooldown": [r["topic"] for r in recs
                               if date.fromisoformat(r["date"]) >= today - timedelta(days=q["topic_cooldown_days"])],
        "pillars_last_5": [r.get("pillar") for r in recs[-5:]],
        "pillars_missing_last_28d": [p for p in PILLARS[:9] if pillar_counts.get(p, 0) == 0],
        "formats_last_8": [r.get("format") for r in recs[-8:]],
        "scenes_unused_28d": sorted(str(p.relative_to(ROOT_PATH)) for p in (ROOT_PATH / "content" / "photos" / "scenes").glob("*.jpg")
                                    if not any((r.get("image_spec") or {}).get("photo") == str(p.relative_to(ROOT_PATH))
                                               and date.fromisoformat(r["date"]) >= today - timedelta(days=28) for r in recs)),
        "photos_used_last_28d": sorted({(r.get("image_spec") or {}).get("photo") for r in recs
                                        if (r.get("image_spec") or {}).get("photo")
                                        and date.fromisoformat(r["date"]) >= today - timedelta(days=28)}),
    }
    hist = ROOT_PATH / "history" / "posts.json"
    if hist.exists():
        past = json.loads(hist.read_text(encoding="utf-8")).get("posts", [])
        out["published_before_engine"] = [{"date": (p.get("date") or "")[:10], "hook": p.get("hook", "")[:120],
                                           "reactions": p.get("reactions"), "comments": p.get("comments")}
                                          for p in past[-30:]]
    con = store.build_index()
    rows = con.execute("SELECT category, COUNT(*), AVG(impressions), AVG(reactions), AVG(comments) "
                       "FROM posts WHERE publish_status='published' GROUP BY category").fetchall()
    out["performance_by_category"] = [dict(zip(["category", "posts", "avg_impr", "avg_react", "avg_comments"], r)) for r in rows]
    _print(out)


def cmd_image(a):
    from . import images
    rec = store.load(schedule.post_id_for(_date(a.date))) or sys.exit("no record")
    if not rec.get("image_spec"):
        sys.exit("record has no image_spec")
    try:
        path = images.render(rec)
    except images.ImageError as e:
        _print({"ok": False, "error": str(e)})
        sys.exit(1)
    rec["image_path"] = path
    rec["image_alt"] = rec["image_spec"]["alt"]
    store.log_event(rec, "image_rendered", path=path)
    _git_persist(a.git)(rec, f"{rec['post_id']}: image")
    if a.git:
        gitsync.commit_and_push(f"{rec['post_id']}: image file", [path])
    _print({"ok": True, "image_path": path})


def cmd_image_url(a):
    """Upload the post image to Zernio media storage and print a public HTTPS URL
    (used to copy images into Google Drive; the URL is saved on the record)."""
    from . import zernio
    from .config import ROOT
    rec = store.load(schedule.post_id_for(_date(a.date))) or sys.exit("no record")
    if not rec.get("image_path"):
        sys.exit("record has no image_path; run `engine image` first")
    if rec.get("image_public_url") and not a.force:
        _print({"post_id": rec["post_id"], "url": rec["image_public_url"], "name": Path(rec["image_path"]).name})
        return
    path = ROOT / rec["image_path"]
    url = zernio.Client().upload_image("", path.read_bytes(), zernio.guess_type(str(path)), path.name)
    rec["image_public_url"] = url
    store.log_event(rec, "image_public_url", url=url)
    _git_persist(a.git)(rec, f"{rec['post_id']}: image public url")
    _print({"post_id": rec["post_id"], "url": url, "name": path.name})


def cmd_validate(a):
    """Verification test: Zernio dry-run of text + image (nothing is published)."""
    from . import zernio
    from .config import ROOT
    s = load_settings()
    acct = (s.get("zernio") or {}).get("account_id")
    rec = store.load(schedule.post_id_for(_date(a.date))) or sys.exit("no record")
    c = zernio.Client()
    url = None
    if rec.get("image_path"):
        path = ROOT / rec["image_path"]
        url = c.upload_image("", path.read_bytes(), zernio.guess_type(str(path)), path.name)
        rec["image_public_url"] = url
    res = c.validate_post(acct, rec["final"], url, (rec.get("cta") or {}).get("first_comment"))
    media = c.validate_media(url) if url else None
    ok = res["valid"] and (media is None or media.get("valid", False))
    rec["zernio_validation"] = {"valid": ok, "post_errors": res["errors"], "post_warnings": res["warnings"],
                                "media": {k: (media or {}).get(k) for k in ("valid", "format", "width", "height", "size", "code")},
                                "checked_at": now_ist().isoformat(timespec="seconds"),
                                "text_sha": __import__("hashlib").sha256(rec["final"].encode()).hexdigest()[:16],
                                "image_path": rec.get("image_path")}
    store.log_event(rec, "zernio_validated", detail="ok" if ok else "FAILED")
    _git_persist(a.git)(rec, f"{rec['post_id']}: zernio validation {'ok' if ok else 'FAILED'}")
    _print(rec["zernio_validation"])
    sys.exit(0 if ok else 1)


def cmd_import_history(a):
    from . import history_import
    _print(history_import.import_export(Path(a.source), download=not a.no_download))


def cmd_import_post_url(a):
    from . import history_import
    out = []
    for u in a.urls:
        try:
            out.append(history_import.import_public_post(u))
        except Exception as e:
            out.append({"url": u, "error": str(e)})
    _print(out)


def cmd_mark_drive(a):
    rec = store.load(schedule.post_id_for(_date(a.date))) or sys.exit("no record")
    rec["drive_file_id"] = a.file_id
    store.log_event(rec, "copied_to_drive", file_id=a.file_id)
    _git_persist(a.git)(rec, f"{rec['post_id']}: copied to Drive")
    print("ok")


def cmd_fetch_analytics(a):
    """Pull impressions/reactions/comments/etc. for recently published posts via Zernio."""
    from . import zernio
    s = load_settings()
    acct = (s.get("zernio") or {}).get("account_id")
    if not acct:
        sys.exit("zernio.account_id not set")
    client = zernio.Client()
    since = now_ist().date() - timedelta(days=a.days)
    out = []
    for rec in store.all_records():
        urn = (rec.get("linkedin") or {}).get("urn")
        if rec["publish_status"] != "published" or not urn or date.fromisoformat(rec["date"]) < since:
            continue
        try:
            m = client.post_analytics(acct, urn)
        except Exception as e:  # keep going; one bad post shouldn't stop the rest
            out.append({"post_id": rec["post_id"], "error": str(e)})
            continue
        rec["analytics"].update({k: m.get(k) for k in ("impressions", "reach", "likes", "comments", "shares",
                                                       "saves", "sends", "engagementRate")})
        rec["analytics"]["reactions"] = m.get("likes")
        rec["analytics"]["reposts"] = m.get("shares")
        rec["analytics"]["updated_at"] = now_ist().isoformat(timespec="seconds")
        store.save(rec)
        out.append({"post_id": rec["post_id"], **rec["analytics"]})
    if a.git and out:
        gitsync.commit_and_push("analytics refresh", ["content/posts"])
    _print(out)


def cmd_comments(a):
    """Read-only: Shweta's unanswered reader comments on a published post (for the reply-draft email)."""
    from . import comments, zernio
    rec = store.load(schedule.post_id_for(_date(a.date))) or sys.exit("no record")
    urn = (rec.get("linkedin") or {}).get("urn")
    if rec["publish_status"] != "published" or not urn:
        _print({"post_id": rec["post_id"], "result": "not_published", "comments": []})
        return
    acct = (load_settings().get("zernio") or {}).get("account_id") or sys.exit("zernio.account_id not set")
    sent = set((rec.get("comment_digest") or {}).get("ids") or []) if a.new_only else set()
    out = comments.unanswered(zernio.Client().post_comments(acct, urn), sent)
    _print({"post_id": rec["post_id"], "url": (rec.get("linkedin") or {}).get("url"), "count": len(out), "comments": out})


def cmd_mark_comments(a):
    rec = store.load(schedule.post_id_for(_date(a.date))) or sys.exit("no record")
    d = rec.setdefault("comment_digest", {"ids": [], "emails": []})
    d["ids"] = sorted(set(d.get("ids") or []) | set(a.ids))
    d.setdefault("emails", []).append({"at": now_ist().isoformat(timespec="seconds"), "message_id": a.message_id,
                                       "count": len(a.ids)})
    store.log_event(rec, "comment_digest_sent", count=len(a.ids))
    _git_persist(a.git)(rec, f"{rec['post_id']}: comment reply drafts sent ({len(a.ids)})")
    print("ok")


def cmd_analytics(a):
    rec = store.load(schedule.post_id_for(_date(a.date))) or sys.exit("no record")
    for k in ("impressions", "reactions", "comments", "reposts"):
        v = getattr(a, k)
        if v is not None:
            rec["analytics"][k] = v
    a_ = rec["analytics"]
    if a_.get("impressions"):
        eng = sum(a_.get(k, 0) or 0 for k in ("reactions", "comments", "reposts"))
        a_["engagement_rate"] = round(eng / a_["impressions"], 4)
    a_["updated_at"] = now_ist().isoformat(timespec="seconds")
    _git_persist(a.git)(rec, f"{rec['post_id']}: analytics")
    _print(a_)


def main(argv=None):
    p = argparse.ArgumentParser(prog="engine")
    sub = p.add_subparsers(dest="cmd", required=True)
    g = lambda sp: sp.add_argument("--git", action="store_true", help="commit+push the change")

    sp = sub.add_parser("new"); sp.add_argument("date"); sp.set_defaults(f=cmd_new)
    sp = sub.add_parser("check"); sp.add_argument("date"); sp.set_defaults(f=cmd_check)
    sp = sub.add_parser("email-body"); sp.add_argument("date"); sp.add_argument("--deadline", help="free text, e.g. '07:30 IST on Thursday 2026-12-03'"); sp.set_defaults(f=cmd_email_body)
    def batch_args(sp):
        sp.add_argument("--tuesday", help="Tuesday of the batch (default: today if Tuesday, else next Tuesday)")
        sp.add_argument("--dates", nargs="+", help="Explicit slot dates instead of a Tuesday batch")
    sp = sub.add_parser("batch-slots"); batch_args(sp); sp.set_defaults(f=cmd_batch_slots)
    sp = sub.add_parser("batch-status"); batch_args(sp); sp.set_defaults(f=cmd_batch_status)
    sp = sub.add_parser("expire-batch"); batch_args(sp); g(sp); sp.set_defaults(f=cmd_expire_batch)
    sp = sub.add_parser("schedule"); sp.add_argument("date"); sp.add_argument("--dry-run", action="store_true"); sp.add_argument("--now"); g(sp); sp.set_defaults(f=cmd_schedule)
    sp = sub.add_parser("sync-scheduled"); g(sp); sp.set_defaults(f=cmd_sync_scheduled)
    sp = sub.add_parser("unschedule"); sp.add_argument("date"); g(sp); sp.set_defaults(f=cmd_unschedule)
    sp = sub.add_parser("alerts"); sp.add_argument("date"); sp.set_defaults(f=cmd_alerts)
    sp = sub.add_parser("mark"); sp.add_argument("date"); sp.add_argument("what", choices=["approval-requested", "reminded"]); sp.add_argument("--message-id", help="Gmail message id returned by send_message"); g(sp); sp.set_defaults(f=cmd_mark)
    sp = sub.add_parser("decide"); sp.add_argument("date"); sp.add_argument("--reply-file"); sp.add_argument("--by", default="shweta"); sp.add_argument("--reply-at", help="ISO time the reply was sent (batch replies skip posts emailed after it)"); g(sp); sp.set_defaults(f=cmd_decide)
    sp = sub.add_parser("decide-batch"); sp.add_argument("--reply-file"); sp.add_argument("--tuesday", help="batch Tuesday (default: this week's)"); sp.add_argument("--by", default="shweta"); sp.add_argument("--reply-at"); g(sp); sp.set_defaults(f=cmd_decide_batch)
    sp = sub.add_parser("comments"); sp.add_argument("date"); sp.add_argument("--new-only", action="store_true", help="leave out comments already sent in a digest"); sp.set_defaults(f=cmd_comments)
    sp = sub.add_parser("mark-comments"); sp.add_argument("date"); sp.add_argument("--ids", nargs="+", required=True); sp.add_argument("--message-id"); g(sp); sp.set_defaults(f=cmd_mark_comments)
    sp = sub.add_parser("publish"); sp.add_argument("date"); sp.add_argument("--dry-run", action="store_true"); sp.add_argument("--now"); sp.add_argument("--via", choices=["api", "composio"], default="api"); g(sp); sp.set_defaults(f=cmd_publish)
    sp = sub.add_parser("record"); sp.add_argument("date"); sp.add_argument("outcome", choices=["published", "failed", "ambiguous"]); sp.add_argument("--urn"); sp.add_argument("--error"); g(sp); sp.set_defaults(f=cmd_record)
    sp = sub.add_parser("mark-published"); sp.add_argument("date"); sp.add_argument("--url", required=True); g(sp); sp.set_defaults(f=cmd_resolve)
    sp = sub.add_parser("reset-publish"); sp.add_argument("date"); sp.set_defaults(url=None); g(sp); sp.set_defaults(f=cmd_resolve)
    sp = sub.add_parser("mode"); sp.add_argument("mode", choices=["approval", "auto", "pause", "resume"]); sp.add_argument("--confirmation"); g(sp); sp.set_defaults(f=cmd_mode)
    sp = sub.add_parser("whoami"); sp.add_argument("--save", action="store_true"); sp.set_defaults(f=cmd_whoami)
    sp = sub.add_parser("status"); sp.add_argument("--last", type=int); sp.set_defaults(f=cmd_status)
    sp = sub.add_parser("history"); sp.set_defaults(f=cmd_history)
    sp = sub.add_parser("analytics"); sp.add_argument("date")
    for k in ("impressions", "reactions", "comments", "reposts"):
        sp.add_argument(f"--{k}", type=int)
    g(sp); sp.set_defaults(f=cmd_analytics)
    sp = sub.add_parser("image"); sp.add_argument("date"); g(sp); sp.set_defaults(f=cmd_image)
    sp = sub.add_parser("image-url"); sp.add_argument("date"); sp.add_argument("--force", action="store_true"); g(sp); sp.set_defaults(f=cmd_image_url)
    sp = sub.add_parser("validate"); sp.add_argument("date"); g(sp); sp.set_defaults(f=cmd_validate)
    sp = sub.add_parser("import-history"); sp.add_argument("source", help="LinkedIn data-export ZIP or folder"); sp.add_argument("--no-download", action="store_true"); sp.set_defaults(f=cmd_import_history)
    sp = sub.add_parser("import-post-url"); sp.add_argument("urls", nargs="+"); sp.set_defaults(f=cmd_import_post_url)
    sp = sub.add_parser("mark-drive"); sp.add_argument("date"); sp.add_argument("file_id"); g(sp); sp.set_defaults(f=cmd_mark_drive)
    sp = sub.add_parser("fetch-analytics"); sp.add_argument("--days", type=int, default=30); g(sp); sp.set_defaults(f=cmd_fetch_analytics)
    sp = sub.add_parser("next-slot"); sp.set_defaults(f=lambda a: print(schedule.next_publish_day(now_ist().date(), load_settings())))
    a = p.parse_args(argv)
    a.f(a)


if __name__ == "__main__":
    main()
