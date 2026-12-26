import datetime

import anvil
import anvil.media
from anvil import *
import anvil.js
from anvil.js import window

from ._anvil_designer import CashTemplate
from ... import bb, cash_rules, lang, lifetime, mine, state

t = lang.t
FIELDS = [("cash", "Money you have on day one", "$", "Your savings and any loan"), ("once", "One-time costs before opening", "$", "Work, equipment, deposits, permits"),
          ("sales", "Sales in a normal month", "$", "Before taxes, once people know you"), ("goods", "Cost of goods", "%", "Food, stock and card fees, as a share of sales"),
          ("fixed", "Fixed costs each month", "$", "Rent, wages, insurance, phone, power"), ("pay", "What you take home each month", "$", ""), ("loan", "Loan payment each month", "$", ""),
          ("ramp", "Sales in the first month", "%", "Share of a normal month"), ("ramp_months", "Months until sales are normal", "", "1 to 12"),
          ("slow", "Sales in a slow month", "%", "Share of a normal month")]


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def table(head, rows, bold_last=False):
    """rows: lists of cells; a cell is text or (text, class). The first cell is the row's heading."""
    def cell(c, tag):
        text, cls = c if isinstance(c, tuple) else (c, "")
        scope = ' scope="row"' if tag == "th" else ""
        return "<%s%s%s>%s</%s>" % (tag, scope, (' class="%s"' % cls) if cls else "", esc(text), tag)
    out = "<table class='ndbb-table'><thead><tr>%s</tr></thead><tbody>" % "".join("<th scope='col'>%s</th>" % esc(h) for h in head)
    for i, r in enumerate(rows):
        out += "<tr%s>%s</tr>" % (" class='ndbb-total'" if bold_last and i == len(rows) - 1 else "", cell(r[0], "th") + "".join(cell(c, "td") for c in r[1:]))
    return out + "</tbody></table>"


class Cash(CashTemplate):
    """#cash (anyone) and #cash/<plan id>: the arithmetic of client_code/cash_rules.py on the person's own numbers.
    A visitor's numbers stay in the browser; a member's are saved in the plan, seen by nobody else. One version and the
    three cases are free; two more versions to compare are part of lifetime access (the server checks it too)."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.sheet = mine.Sheet("cash", args[0] if args else mine.newest_id())
        plan, d = self.sheet.plan, self.sheet.data
        self.versions = [v for v in d.get("versions") or [] if isinstance(v, dict) and isinstance(v.get("n"), dict)][:3]
        self.example = not self.versions
        if self.example:
            self.versions = [{"name": t("My numbers"), "n": dict(cash_rules.EXAMPLE)}]
        self.i, self.case, self._bars = 0, "plan", []
        self.plan_line.visible = bool(plan)
        n = self.dom_nodes
        n["plan_name"].textContent = plan["title"] if plan else ""
        n["where"].textContent = t("Saved in your plan. Nobody else sees it, not even with a shared link.") if plan else t("Your numbers stay in this browser.")
        self.budget_button.visible = bool(plan and plan.get("costs"))
        self.picker_field.visible = mine.plan_picker(self.picker, "cash", self.sheet)
        self.start_box.items = [(lang.MONTHS[lang.code()][m], str(m + 1)) for m in range(12)]
        self.ver_panel.add_event_handler("x-chip", self._pick_version)
        self.scen_panel.add_event_handler("x-chip", self._pick_case)
        for ev in ("pointerover", "click"):
            n["chart"].addEventListener(ev, anvil.js.report_exceptions(self._hover))
        self.fields()
        self.draw()

    @property
    def n(self):
        return self.versions[self.i]["n"]

    # ---- the slow months (Items/Question asks: answers, answer)
    @property
    def answers(self):
        return {"slow_months": [str(m) for m in cash_rules.clean(self.n)["slow_months"]]}

    def answer(self, key, value):
        have = list(cash_rules.clean(self.n)["slow_months"])
        m = int(value)
        if m in have:
            have.remove(m)
        elif len(have) >= 3:
            state.toast(t("Three slow months at most: take one off first."))
            return
        else:
            have.append(m)
        self.put("slow_months", sorted(have))

    def fields(self):
        c = cash_rules.clean(self.n)
        self.num_panel.items = [{"key": k, "label": t(label), "unit": unit, "hint": t(hint), "value": c[k], "host": self} for k, label, unit, hint in FIELDS]
        self.start_box.selected_value = str(c["start"])
        self.slow_panel.items = [{"key": "slow_months", "multi": True, "label": t("Slow months (up to three)"), "host": self,
                                  "opts": [[str(m + 1), lang.MONTHS[lang.code()][m]] for m in range(12)]}]

    def put(self, key, value):
        self.n[key] = value
        self.example = False
        self.save()
        self.draw()

    def save(self):
        return self.sheet.save({"versions": [{"name": v["name"], "n": cash_rules.clean(v["n"])} for v in self.versions]})

    # ---- everything that follows from the numbers
    def draw(self):
        n, m = self.dom_nodes, lang.money
        months = lang.MONTHS[lang.code()]
        runs = {k: cash_rules.run(self.n, pct, late) for k, _, pct, late in cash_rules.SCENARIOS}
        r = self.r = runs[self.case]
        self.example_note.visible = self.example
        self.scen_panel.items = [{"key": k, "label": t(label), "on": k == self.case, "group": "case"} for k, label, _, _ in cash_rules.SCENARIOS]
        self.ver_panel.items = [{"key": str(i), "label": v["name"], "on": i == self.i, "group": "ver"} for i, v in enumerate(self.versions)] if len(self.versions) > 1 else []
        self.add_version.visible = len(self.versions) < 3 and bool(self.sheet.plan) and not self.example
        low = r["low"]
        n["headline"].textContent = (t("You would run out of money. You need %s more to get through the year.") % m(r["short"], False)) if r["short"] else (
            t("Your lowest point: %s left, at the end of %s.") % (m(low["bank"], False), months[low["month"] - 1]))
        n["headline"].classList.toggle("is-bad", bool(r["short"]))
        bits = []
        if r["even"] is not None:
            bits.append(t("A month pays for itself from %s in sales.") % m(r["even"], False))
        bits.append((t("The first month that pays for itself: %s.") % months[r["rows"][r["first_positive"] - 1]["month"] - 1]) if r["first_positive"] else t("No month of the first year pays for itself."))
        n["explain"].textContent = " ".join(bits)
        self.chart(r, months)
        head = [t(x) for x in ("Month", "Sales", "Cost of goods", "Fixed costs", "You", "Loan", "Left over", "In the bank")]
        rows = [[t("Day one"), "", "", "", "", "", "", (m(r["day_one"], False), "ndbb-neg" if r["day_one"] < 0 else "")]]
        for x in r["rows"]:
            rows.append([months[x["month"] - 1] + (" (" + t("slow") + ")" if x["slow"] else ""), m(x["sales"], False), m(x["goods"], False), m(x["fixed"], False), m(x["pay"], False),
                         m(x["loan"], False), (m(x["net"], False), "ndbb-neg" if x["net"] < 0 else ""), (m(x["bank"], False), "ndbb-neg" if x["bank"] < 0 else "")])
        y = r["year"]
        rows.append([t("Year")] + [m(y[k], False) for k in ("sales", "goods", "fixed", "pay", "loan", "net")] + [m(r["rows"][-1]["bank"], False)])
        n["table"].innerHTML = table(head, rows, True)
        n["cases"].innerHTML = self.compare([(t(label), runs[k]) for k, label, _, _ in cash_rules.SCENARIOS], months)
        self.versions_part.visible = len(self.versions) > 1
        if len(self.versions) > 1:
            n["versions"].innerHTML = self.compare([(v["name"], cash_rules.run(v["n"])) for v in self.versions], months)
        self.how(r, months)

    def compare(self, named, months):
        m = lang.money
        lines = [("Lowest point", lambda r: m(min(r["low"]["bank"], r["day_one"]), False)), ("When", lambda r: t("Day one") if r["day_one"] <= r["low"]["bank"] else months[r["low"]["month"] - 1]),
                 ("Extra money needed", lambda r: m(r["short"], False)), ("Sales in the year", lambda r: m(r["year"]["sales"], False)), ("In the bank after 12 months", lambda r: m(r["rows"][-1]["bank"], False))]
        return table([""] + [x[0] for x in named], [[t(label)] + [f(r) for _, r in named] for label, f in lines])

    def chart(self, r, months):
        """Bank balance at each month's end: bars from a zero line, below zero in the warning colour, slow months named."""
        vals = [x["bank"] for x in r["rows"]]
        hi, lo = max(vals + [0]), min(vals + [0])
        span = (hi - lo) or 1.0
        w, h, top, left = 640.0, 220.0, 14.0, 4.0
        step = (w - left) / 12
        zero = top + (h - top) * hi / span
        out = "<svg viewBox='0 0 640 262' role='img' aria-label='%s'><line class='ndbb-axis' x1='0' x2='640' y1='%.1f' y2='%.1f'/>" % (esc(t("Money in the bank at the end of each month")), zero, zero)
        for i, x in enumerate(r["rows"]):
            y = top + (h - top) * (hi - max(x["bank"], 0)) / span
            tall = max(1.5, (h - top) * abs(x["bank"]) / span)
            cx = left + step * i
            cls = ("neg " if x["bank"] < 0 else "") + ("low" if x is r["low"] else "")
            out += "<g data-i='%d'><rect class='hit' x='%.1f' y='0' width='%.1f' height='262'/><rect class='bar %s' x='%.1f' y='%.1f' width='%.1f' height='%.1f' rx='3'/>" % (i, cx, step, cls, cx + 9, y, step - 18, tall)
            out += "<text x='%.1f' y='240' text-anchor='middle'>%s</text>" % (cx + step / 2, esc(lang.SHORT[lang.code()][x["month"] - 1]))
            if x["slow"]:
                out += "<text class='slow' x='%.1f' y='256' text-anchor='middle'>%s</text>" % (cx + step / 2, esc(t("slow")))
            out += "</g>"
        n = self.dom_nodes
        n["chart"].innerHTML = out + "</svg>"
        n["chart_title"].textContent = t("Money in the bank at the end of each month")
        self.read(r["rows"].index(r["low"]))

    def read(self, i):
        x = self.r["rows"][i]
        self.dom_nodes["readout"].textContent = t("%s: sales %s, left over %s, in the bank %s") % (
            lang.MONTHS[lang.code()][x["month"] - 1], lang.money(x["sales"], False), lang.money(x["net"], False), lang.money(x["bank"], False))

    def _hover(self, event):
        g = event.target.closest("g[data-i]")
        if g:
            self.read(int(g.getAttribute("data-i")))

    def how(self, r, months):
        """The formulas, filled in with the person's own numbers for the lowest month."""
        c, m, x = r["n"], lang.money, r["low"]
        late = [s[3] for s in cash_rules.SCENARIOS if s[0] == self.case][0]
        pct = [s[2] for s in cash_rules.SCENARIOS if s[0] == self.case][0]
        before = r["day_one"] if x["m"] == 1 else r["rows"][x["m"] - 2]["bank"]
        p = lambda v: ("%.1f" % v).rstrip("0").rstrip(".").replace(".", "," if lang.code() == "fr" else ".") + ("\u00a0%" if lang.code() == "fr" else "%")
        month = months[x["month"] - 1]
        rows = [(t("Day one"), "%s - %s = %s" % (m(c["cash"]), m(c["once"]), m(r["day_one"]))),
                (t("Sales in %s") % month, "0" if x["m"] <= late else "%s x %s%s%s = %s" % (m(c["sales"]), p(cash_rules.ramp_at(c, x["m"] - late)), (" x " + p(c["slow"])) if x["slow"] else "",
                                                                                      (" x " + p(pct)) if pct != 100 else "", m(x["sales"]))),
                (t("Cost of goods"), "%s x %s = %s" % (m(x["sales"]), p(c["goods"]), m(x["goods"]))),
                (t("Left over"), "%s - %s - %s - %s - %s = %s" % (m(x["sales"]), m(x["goods"]), m(x["fixed"]), m(x["pay"]), m(x["loan"]), m(x["net"]))),
                (t("In the bank"), "%s + (%s) = %s" % (m(before), m(x["net"]), m(x["bank"])))]
        if r["even"] is not None:
            rows.append((t("Sales a month needs"), "(%s + %s + %s) / (100%% - %s) = %s" % (m(c["fixed"]), m(c["pay"]), m(c["loan"]), p(c["goods"]), m(r["even"]))))
        rows.append((t("Start-up months"), t("Sales grow in a straight line from %s in month 1 to 100%% in month %d.") % (p(c["ramp"]), c["ramp_months"])))
        self.dom_nodes["how"].innerHTML = "".join("<div><dt>%s</dt><dd>%s</dd></div>" % (esc(a), esc(b)) for a, b in rows)

    # ---- buttons
    def _pick_case(self, key, **event_args):
        self.case = key
        self.draw()
        state.refocus(self.scen_panel, "case:" + key)

    def _pick_version(self, key, **event_args):
        self.i = int(key)
        self.fields()
        self.draw()
        state.refocus(self.ver_panel, "ver:" + key)

    @handle("start_box", "change")
    def start_box_change(self, **event_args):
        self.put("start", int(self.start_box.selected_value))

    @handle("picker", "change")
    def picker_change(self, **event_args):
        mine.picked(self.picker, "cash")

    @handle("budget_button", "click")
    def budget_button_click(self, **event_args):
        got = cash_rules.from_budget((self.sheet.plan or {}).get("costs"))
        if self.example:
            self.versions[0]["n"] = dict(cash_rules.DEFAULTS)
        self.n.update(got)
        self.example = False
        self.save()
        self.fields()
        self.draw()
        state.toast(t("One-time and monthly costs now match your budget."), "ok")

    @handle("example_button", "click")
    def example_button_click(self, **event_args):
        if not self.example and not confirm(t("The example replaces the numbers you typed in this version."), title=t("Show the example?"),
                                            buttons=[(t("Cancel"), False), (t("Show it"), True)], role="app-dialog"):
            return
        self._reset(cash_rules.EXAMPLE, True)

    @handle("clear_button", "click")
    def clear_button_click(self, **event_args):
        if not self.example and not confirm(t("Every number in this version goes back to zero."), title=t("Start empty?"),
                                            buttons=[(t("Cancel"), False), (t("Start empty"), True)], role="app-dialog"):
            return
        self._reset(cash_rules.DEFAULTS, False)

    def _reset(self, numbers, example):
        self.versions[self.i]["n"] = dict(numbers)
        self.example = example
        if not example:
            self.save()
        elif len(self.versions) == 1:
            self.sheet.save({})   # an example is never kept as somebody's own plan
        self.fields()
        self.draw()

    @handle("add_version", "click")
    def add_version_click(self, **event_args):
        if not lifetime.gate("A second version of the cash plan", was_free=True):
            return
        name = t("Version %d") % (len(self.versions) + 1)
        self.versions.append({"name": name, "n": dict(self.n)})
        if not self.save():
            self.versions.pop()
            return
        self.i = len(self.versions) - 1
        self.fields()
        self.draw()
        state.toast(t("Saved. Change the numbers and compare the versions below."), "ok")

    @handle("csv_button", "click")
    def csv_button_click(self, **event_args):
        lines = ["Month,Sales,Goods,Fixed,Owner,Loan,Net,Bank", "Day one,,,,,,,%.2f" % self.r["day_one"]]
        for x in self.r["rows"]:
            lines.append("%s,%.2f,%.2f,%.2f,%.2f,%.2f,%.2f,%.2f" % (lang.MONTHS["en"][x["month"] - 1], x["sales"], x["goods"], x["fixed"], x["pay"], x["loan"], x["net"], x["bank"]))
        anvil.media.download(anvil.BlobMedia("text/csv", "\r\n".join(lines).encode("utf-8"), name="cash-plan-%s.csv" % datetime.date.today().isoformat()))

    @handle("print_button", "click")
    def print_button_click(self, **event_args):
        window.print()
