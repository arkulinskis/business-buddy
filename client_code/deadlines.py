"""Deadline reminders (#dates): what a business owes and when, from its own facts. Pure Python; nothing is sent to anyone.

    build(facts, today)  -> [{"date" ISO, "title", "why" (what the date depends on), "src", "key", "repeat"}], next 14 months, soonest first
    missing(facts)       -> which facts would add dates (sentences)
    ics(items, title, stamp) -> a calendar file (RFC 5545), all-day events with reminders 14 days and 1 day before
facts: name own|other|inc|partners, start ISO, reg_year int or None (year registered with the REQ), year_end "MM-DD", gst none|annual|quarterly|monthly,
instalments bool, hire bool, hire_start ISO, lease_renewal ISO, permits {"mapaq": ISO, "racj": ISO} (the date printed on each)."""
import datetime as dt

from . import lang

t = lang.t
DEFAULTS = {"name": "other", "start": "", "reg_year": "", "year_end": "12-31", "gst": "none", "instalments": False, "hire": False,
            "hire_start": "", "mapaq": "", "racj": "", "lease": ""}


def parse(v):
    try:
        d = dt.date(int(v[0:4]), int(v[5:7]), int(v[8:10]))
    except (TypeError, ValueError, IndexError):
        return None
    return d if 2000 <= d.year <= 2100 else None


def month_end(y, m):
    return (dt.date(y + (m == 12), m % 12 + 1, 1) - dt.timedelta(days=1))


def add_months(d, n):
    """The same day n months later; the last day of a month stays the last day (Dec 31 + 3 = Mar 31, Aug 31 + 6 = Feb 28)."""
    m = d.month - 1 + n
    y, m = d.year + m // 12, m % 12 + 1
    end = month_end(y, m)
    return end if d == month_end(d.year, d.month) else dt.date(y, m, min(d.day, end.day))


def clean(facts):
    f = dict(DEFAULTS)
    for k in DEFAULTS:
        v = (facts or {}).get(k)
        if v is not None:
            f[k] = bool(v) if isinstance(DEFAULTS[k], bool) else str(v)[:10]
    if f["name"] not in ("own", "other", "inc", "partners"):
        f["name"] = "other"
    if f["gst"] not in ("none", "annual", "quarterly", "monthly"):
        f["gst"] = "none"
    if parse("2025-%s" % f["year_end"]) is None or f["name"] != "inc":
        f["year_end"] = "12-31"
    return f


def build(facts, today):
    f = clean(facts)
    now = parse(today)
    until = add_months(now, 14)
    start = parse(f["start"])
    out = []

    def add(d, key, title, why, src):
        if d is not None and now <= d <= until:
            out.append({"date": d.isoformat(), "key": key, "title": t(title), "why": why, "src": src})

    inc = f["name"] == "inc"
    years = range(now.year - 1, until.year + 1)
    me, ye_d = int(f["year_end"][:2]), int(f["year_end"][3:])

    def year_end(y):
        return month_end(y, me) if ye_d >= 28 else dt.date(y, me, ye_d)

    # ---- registration
    if start and f["name"] in ("other", "partners"):
        add(start + dt.timedelta(days=60), "reg", "Last day to register your business with the Registraire", t("60 days after your start date. Required because you use a name other than your own first and last name."), "req")
    reg = int(f["reg_year"]) if f["reg_year"].isdigit() else None
    if reg:
        for y in years:
            if inc and y > reg:
                e = year_end(y)
                add(add_months(e, 6), "dma%d" % y, "File the yearly update with the Registraire", t("Within 6 months of your company's year-end."), "reqdma")
                add(add_months(e, 2), "dmafee%d" % y, "Pay the Registraire's yearly fee", t("Within 2 months of your company's year-end."), "reqdma")
            elif not inc and y > reg:
                add(dt.date(y, 6, 15), "dma%d" % y, "File the yearly update with the Registraire", t("June 15, starting the year after you registered (%d).") % reg, "reqdma")
                if y > reg + 1:
                    add(dt.date(y, 4, 30), "dmafee%d" % y, "Pay the Registraire's yearly fee", t("April 30. Not due in the year you register or the year after."), "reqdma")
    # ---- income tax
    if start:
        for y in years:
            if inc:
                e = year_end(y)
                if e >= start:
                    add(add_months(e, 2), "t2pay%d" % y, "Pay your company's income tax balance", t("2 months after your year-end. Some small Canadian-controlled companies have 3: ask your accountant."), "cradates")
                    add(add_months(e, 6), "t2%d" % y, "File your company's income tax returns", t("6 months after your year-end."), "cradates")
            elif y > start.year:
                add(dt.date(y, 4, 30), "t1pay%d" % y, "Pay your income tax balance", t("April 30, for the year %d. It is due before the return is.") % (y - 1), "cradates")
                add(dt.date(y, 6, 15), "t1%d" % y, "File your income tax returns (Canada and Qu\u00e9bec)", t("June 15 when you or your partner is self-employed."), "cradates")
            if f["instalments"] and not inc and y >= start.year:
                for m in (3, 6, 9, 12):
                    add(dt.date(y, m, 15), "inst%d%d" % (y, m), "Pay an income tax instalment", t("Only if the tax office asked you for instalments."), "cradates")
    # ---- GST and QST
    if f["gst"] != "none":
        if f["gst"] == "annual":
            for y in years:
                if start and year_end(y) < start:
                    continue
                if inc or f["year_end"] != "12-31":
                    add(add_months(year_end(y), 3), "gst%d" % y, "File and pay the GST and QST for the year", t("3 months after your year-end, because you file once a year."), "gstfile")
                else:
                    add(dt.date(y + 1, 4, 30), "gstpay%d" % y, "Pay the GST and QST for the year", t("April 30, because you are self-employed, file once a year and your year ends on December 31."), "gstfile")
                    add(dt.date(y + 1, 6, 15), "gst%d" % y, "File the GST and QST return for the year", t("June 15, because you are self-employed, file once a year and your year ends on December 31."), "gstfile")
        else:
            step = 3 if f["gst"] == "quarterly" else 1
            d = year_end(now.year - 2)
            for _ in range(60):
                d = add_months(d, step)
                if start is None or d >= start:
                    add(add_months(d, 1), "gst" + d.isoformat(), "File and pay the GST and QST", t("One month after the period that ends on %s.") % lang.date(d.isoformat()), "gstfile")
    # ---- employees
    if f["hire"]:
        first = parse(f["hire_start"])
        if first:
            add(first + dt.timedelta(days=60), "cnesst", "Last day to register with the CNESST", t("60 days after your first worker's first day. You can do it up to 30 days before that day."), "cnesst")
        since = first or start   # no wages before the business itself starts
        for y in years:
            if since and y > since.year:
                add(dt.date(y, 3, 14), "wages%d" % y, "Send the statement of wages to the CNESST", t("Before March 15 each year, even if you paid no wages."), "cnsal")
                add(month_end(y, 2), "slips%d" % y, "Give the RL-1 and T4 slips to your workers and file them", t("The last day of February, for the wages of %d.") % (y - 1), "rl1")
    # ---- dates printed on the person's own papers
    for key, title, src in (("mapaq", "Renew the MAPAQ food permit", "mapaq"), ("racj", "Pay the yearly alcohol permit fee", "racjfee"), ("lease", "Your lease: last day to give notice", "")):
        add(parse(f[key]), key, title, t("The date you typed from your own paper."), src)
    out.sort(key=lambda i: (i["date"], i["title"]))
    for i in out:
        d = parse(i["date"])
        i["weekend"] = d.weekday() >= 5 and i["src"] in ("cradates", "gstfile", "rl1")
    return out


def missing(facts):
    f = clean(facts)
    out = []
    if not f["start"]:
        out.append(t("Add your start date to see income tax and registration dates."))
    if not f["reg_year"]:
        out.append(t("Add the year you registered to see the Registraire's yearly update."))
    if f["gst"] == "none":
        out.append(t("Say how often you file the GST and QST once you are registered."))
    if f["hire"] and not f["hire_start"]:
        out.append(t("Add your first worker's first day to see the CNESST date."))
    return out


def _esc(s):
    return s.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def _fold(line):
    """RFC 5545: lines of at most 75 bytes; continuation lines start with a space."""
    out, cur, size = [], "", 0
    for ch in line:
        o = ord(ch)
        n = 1 if o < 128 else 2 if o < 2048 else 3 if o < 65536 else 4
        if size + n > 73:
            out.append(cur)
            cur, size = " ", 1
        cur += ch
        size += n
    out.append(cur)
    return "\r\n".join(out)


def ics(items, title, stamp, link=lambda sid: ""):
    L = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Business Buddy//Deadlines//EN", "CALSCALE:GREGORIAN", "X-WR-CALNAME:" + _esc(title)]
    for i in items:
        d = parse(i["date"])
        url = link(i["src"]) if i["src"] else ""
        L += ["BEGIN:VEVENT", "UID:%s-%s@businessbuddy.yourupskill.com" % (i["key"], i["date"]), "DTSTAMP:" + stamp,
              "DTSTART;VALUE=DATE:" + i["date"].replace("-", ""), "DTEND;VALUE=DATE:" + (d + dt.timedelta(days=1)).isoformat().replace("-", ""),
              "SUMMARY:" + _esc(i["title"]), "DESCRIPTION:" + _esc(i["why"] + (" " + url if url else "")), "TRANSP:TRANSPARENT"]
        for days in (14, 1):
            L += ["BEGIN:VALARM", "ACTION:DISPLAY", "DESCRIPTION:" + _esc(i["title"]), "TRIGGER:-P%dD" % days, "END:VALARM"]
        L.append("END:VEVENT")
    L.append("END:VCALENDAR")
    return "\r\n".join(_fold(x) for x in L) + "\r\n"
