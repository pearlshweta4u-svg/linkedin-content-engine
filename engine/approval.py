"""Parse Shweta's email replies. The scheduled Claude run reads the Gmail thread
and passes the reply body here, so the decision logic is deterministic and tested."""
from __future__ import annotations

import re

_QUOTE_START = re.compile(r"^(on .+wrote:|-----original message|from: |>)", re.I)


def strip_quoted(body: str) -> str:
    """Keep only what Shweta typed above the quoted original email."""
    lines = []
    for line in body.replace("\r\n", "\n").split("\n"):
        if _QUOTE_START.match(line.strip()):
            break
        lines.append(line)
    return "\n".join(lines).strip()


def parse_reply(body: str) -> dict:
    """Returns {"decision": approve|skip|edit|unclear, "text": edited text or None, "note": str}.

    Accepted forms (case-insensitive, first word decides):
      APPROVE / APPROVED / YES / OK / GO                -> approve
      SKIP / NO / REJECT                                -> skip
      EDIT <newline> full replacement post text         -> edit (needs re-check, then approval)
      APPROVE WITH EDIT <newline> full replacement text -> approve the edited text as-is
    Anything else is 'unclear' and triggers a clarification email; never a publish.
    """
    text = strip_quoted(body)
    if not text:
        return {"decision": "unclear", "text": None, "note": "empty reply"}
    first, _, rest = text.partition("\n")
    head = first.strip().lower().rstrip(".!:")
    rest = rest.strip()

    if re.fullmatch(r"approve(d)?\s+with\s+edits?", head):
        if len(rest.split()) < 20:
            return {"decision": "unclear", "text": None, "note": "approve-with-edit but no post text below"}
        return {"decision": "approve", "text": rest, "note": "approved with Shweta's own edit"}
    if re.fullmatch(r"edits?", head):
        if len(rest.split()) < 20:
            return {"decision": "unclear", "text": None, "note": "EDIT without replacement text; treat as change request"}
        return {"decision": "edit", "text": rest, "note": "replacement text supplied"}
    if re.fullmatch(r"(approve(d)?|yes|ok(ay)?|go|publish)(\s+it)?", head):
        return {"decision": "approve", "text": None, "note": rest or None}
    if re.fullmatch(r"(skip|no|reject(ed)?|don'?t post)", head):
        return {"decision": "skip", "text": None, "note": rest or None}
    return {"decision": "unclear", "text": None, "note": first[:200]}


# One reply for the whole Tuesday batch (Shweta's team, 15 Dec 2026: "Reply all -> implement it").
_DAYS = {"mon": 0, "monday": 0, "tue": 1, "tues": 1, "tuesday": 1, "wed": 2, "weds": 2, "wednesday": 2,
         "thu": 3, "thur": 3, "thurs": 3, "thursday": 3, "fri": 4, "friday": 4}
_APPROVE = r"(?:approve(?:d)?|yes|ok(?:ay)?|go)"
_SKIP = r"(?:skip|no|reject(?:ed)?)"


def _days(s: str) -> list[int] | None:
    parts = [p for p in re.split(r"[\s,&/+]+|\band\b", s.lower()) if p]
    out = []
    for p in parts:
        p = p.strip(".!:;")
        if not p:
            continue
        if p not in _DAYS:
            return None
        out.append(_DAYS[p])
    return out or None


def parse_batch_reply(body: str) -> dict | None:
    """Batch-wide reply, or None if the reply isn't one (then parse_reply handles it).

    Accepted lines (case-insensitive; one or more lines, later lines override earlier ones):
      APPROVE ALL                      -> every pending post in the batch
      APPROVE ALL EXCEPT Fri[, Mon]    -> all approved, the named days skipped
      APPROVE Wed, Thu                 -> only those days approved (others untouched)
      SKIP Fri  /  SKIP ALL            -> skipped
    Returns {"all": "approve"|"skip"|None, "days": {weekday_int: "approve"|"skip"}}.
    Any other text on a decision line makes the whole reply None (never guess).
    """
    text = strip_quoted(body)
    if not text:
        return None
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    res = {"all": None, "days": {}}
    matched = False
    for i, line in enumerate(lines):
        l = line.lower().rstrip(".!")
        m = re.fullmatch(rf"({_APPROVE}|{_SKIP})\s+(?:them\s+)?all(?:\s+posts)?(?:\s*[,;]?\s*(?:except|but(?:\s+not)?|apart from)\s+(.+))?", l)
        if m:
            act = "skip" if re.fullmatch(_SKIP, m.group(1)) else "approve"
            res["all"] = act
            if m.group(2):
                ds = _days(m.group(2))
                if ds is None:
                    return None
                for d in ds:
                    res["days"][d] = "skip" if act == "approve" else "approve"
            matched = True
            continue
        m = re.fullmatch(rf"({_APPROVE}|{_SKIP})\s+(.+)", l)
        if m and _days(m.group(2)) is not None:
            act = "skip" if re.fullmatch(_SKIP, m.group(1)) else "approve"
            for d in _days(m.group(2)):
                res["days"][d] = act
            matched = True
            continue
        if not matched:
            return None   # first line isn't a batch command: not a batch reply
        break             # a note after the commands ("thanks!") ends them
    return res if matched else None
