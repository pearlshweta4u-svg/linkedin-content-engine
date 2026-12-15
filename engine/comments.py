"""Tuesday comment-reply drafts (15 Dec 2026, review item C, option 3).

The 10:00 and 11:00 Tuesday approvals runs list the reader comments on Tuesday's post that Shweta
hasn't answered, draft a reply for each, and email her the drafts. She posts the replies herself
on LinkedIn: nothing here writes to LinkedIn or Zernio. Commenter names are shown in the email to
help her reply but never stored; the record keeps only the comment ids already sent."""
from __future__ import annotations


def unanswered(raw: list[dict], already_sent: set[str] | None = None) -> list[dict]:
    """Top-level reader comments with no reply from Shweta, oldest first, minus those already in a digest."""
    already_sent = already_sent or set()
    out = []
    for c in raw:
        frm = c.get("from") or {}
        if frm.get("isOwner") or c.get("isHidden"):
            continue
        if any((r.get("from") or {}).get("isOwner") for r in c.get("replies") or []):
            continue
        cid = str(c.get("id") or "")
        if not cid or cid in already_sent:
            continue
        text = (c.get("message") or "").strip()
        out.append({"id": cid, "first_name": (frm.get("name") or "").split(" ")[0],
                    "headline": (frm.get("headline") or "")[:120], "text": text,
                    "short": len(text.split()) <= 2, "at": c.get("createdTime"), "likes": c.get("likeCount") or 0})
    return sorted(out, key=lambda x: x["at"] or "")
