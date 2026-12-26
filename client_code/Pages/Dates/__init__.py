import datetime

import anvil
import anvil.media
from anvil import *
from anvil.js import window

from ._anvil_designer import DatesTemplate
from ... import deadlines, lang, mine, official, state
from ...Items.PathStep import fill_list

t = lang.t


class Dates(DatesTemplate):
    """#dates (anyone) and #dates/<plan id>: tax, registration, CNESST and permit dates worked out from the business's own
    facts (client_code/deadlines.py), shown with what each depends on, and as a calendar file made in the browser."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.sheet = mine.Sheet("dates", args[0] if args else mine.newest_id())
        plan = self.sheet.plan
        f = dict(self.sheet.data)
        if plan:
            path = (plan.get("facts") or {}).get("path") or {}
            f.setdefault("start", plan.get("target_date") or "")
            f.setdefault("name", path.get("name") or "other")
            f.setdefault("hire", bool(plan.get("hiring") or path.get("hire")))
        self.f = deadlines.clean(f)
        self.plan_line.visible = bool(plan)
        self.dom_nodes["plan_name"].textContent = plan["title"] if plan else ""
        self.picker_field.visible = mine.plan_picker(self.picker, "dates", self.sheet)
        y = datetime.date.today().year
        self.f_name.items = [(t("Alone, under my own first and last name"), "own"), (t("Alone, under another name"), "other"), (t("Partners"), "partners"), (t("A company (incorporated)"), "inc")]
        self.f_reg.items = [(t("Not registered yet"), "")] + [(str(v), str(v)) for v in range(y + 1, y - 9, -1)]
        self.f_ye.items = [(lang.date("2025-%02d-%02d" % (m, deadlines.month_end(2025, m).day), year=False), "%02d-%02d" % (m, deadlines.month_end(2025, m).day)) for m in range(1, 13)]
        self.f_gst.items = [(t("Not registered for the taxes"), "none"), (t("Once a year"), "annual"), (t("Every three months"), "quarterly"), (t("Every month"), "monthly")]
        self.boxes = [("name", self.f_name), ("reg_year", self.f_reg), ("year_end", self.f_ye), ("gst", self.f_gst)]
        self.days = [("start", self.f_start), ("hire_start", self.f_first), ("mapaq", self.f_mapaq), ("racj", self.f_racj), ("lease", self.f_lease)]
        for k, b in self.boxes:
            b.selected_value = self.f[k]
            b.add_event_handler("change", self.changed)
        for k, b in self.days:
            state.set_control_attr(b, "type", "date")
            b.text = self.f[k]
            b.add_event_handler("change", self.changed)
        for k, b in (("instalments", self.f_inst), ("hire", self.f_hire)):
            b.checked = self.f[k]
            b.add_event_handler("change", self.changed)
        self.draw()

    def changed(self, **event_args):
        f = {k: b.selected_value or "" for k, b in self.boxes}
        f.update({k: b.text or "" for k, b in self.days})
        f.update(instalments=bool(self.f_inst.checked), hire=bool(self.f_hire.checked))
        self.f = deadlines.clean(f)
        self.sheet.save(self.f)
        self.draw()

    def draw(self):
        self.items_now = deadlines.build(self.f, datetime.date.today().isoformat())
        n = self.dom_nodes
        k = len(self.items_now)
        n["count"].textContent = t("1 date ahead") if k == 1 else t("%d dates ahead") % k
        self.dates_panel.items = self.items_now
        fill_list(n["missing"], deadlines.missing(self.f))
        self.ye_field.visible = self.f["name"] == "inc"
        self.hire_field.visible = self.f["hire"]
        self.ics_button.enabled = bool(k)

    @handle("picker", "change")
    def picker_change(self, **event_args):
        mine.picked(self.picker, "dates")

    @handle("ics_button", "click")
    def ics_button_click(self, **event_args):
        title = self.sheet.plan["title"] if self.sheet.plan else "Business Buddy"
        stamp = datetime.datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
        text = deadlines.ics(self.items_now, title, stamp, lambda s: official.link(s, lang.code()))
        anvil.media.download(anvil.BlobMedia("text/calendar", text.encode("utf-8"), name="business-buddy-dates.ics"))
        state.toast(t("Open the file to add the dates to your calendar."), "ok")

    @handle("print_button", "click")
    def print_button_click(self, **event_args):
        window.print()
