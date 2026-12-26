import datetime

from anvil import *
from anvil.js import window

from ._anvil_designer import LandingTemplate
from ... import bb, lang, lifetime, official, path_rules, state

# The app's video on the Addanapp YouTube channel (APP_MAKER/youtube/manifest.json), shown in the Watch section.
YT_VIDEO = "tcypmvWqHlU"
# The step-by-step how-to video (APP_MAKER/youtube/watch_both.py), the second frame in the Watch section.
YT_HOWTO = "fppVEDBd-kg"


t = lang.t
SHOPS = ("cafe", "bakery", "barber-shop", "beauty-studio", "florist", "thrift-store", "depanneur", "bike-repair", "pet-grooming", "tattoo-studio", "catering", "auto-repair")
PAPERS = [("req", "Business number"), ("lease", "Lease"), ("occupancy", "Occupancy permit"), ("mapaq", "MAPAQ food permit"), ("sign", "Sign permit")]
KINDS = [("cafe", "Coffee shop"), ("shop", "Shop or studio"), ("home", "At home")]


class Landing(LandingTemplate):
    """#landing (Persuade; also "About" for members): an example shop whose door opens when its papers are ticked (the real
    rules of path_rules.py), the 19 occupancy fees, the tools, the guides, the FAQ and the videos (Watch section)."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        me = state.me()
        self.guest_cta.visible = not me
        self.member_cta.visible = bool(me)
        self.type_box.items = [(t(bb.guide_info(s)["name"]), s) for s in SHOPS if bb.guide_info(s)]
        self.type_box.selected_value = "cafe"
        self.have, self.kind = {"req", "lease"}, "cafe"
        self.papers_panel.add_event_handler("x-chip", self._paper)
        self.kind_panel.add_event_handler("x-chip", self._kind)
        self.draw()
        self.fees()
        cats = []
        for c in bb.DATA["categories"]:
            row = dict(c)
            row["n"] = len([g for g in bb.DATA["guides"] if g["cat"] == c["id"]])
            cats.append(row)
        self.cats_panel.items = cats
        self.guides_english.visible = lang.code() != "en"
        free = t("Yes. The guides, the permit path, the lease check, the deadlines, the letters to the city and one launch plan are free.")
        if lifetime.gate_on():
            free += " " + t("All the letters, more plans and more versions of the cash plan cost US$%d once, with no subscription.") % (lifetime.status().get("price") or 19)
        self.dom_nodes["free_answer"].textContent = free
        self.dom_nodes["yt_cover"].addEventListener("click", self._play)
        self.dom_nodes["yt_cover_howto"].addEventListener("click", self._play_howto)

    def pick_language(self, event):
        window.BBL.set(event.currentTarget.getAttribute("data-set"))

    # ---- the example shop
    def draw(self):
        slug = self.type_box.selected_value
        g = bb.guide(slug)
        res = path_rules.build({"type": slug, "place": "premises", "name": "other", "sign": True}, (g or {}).get("permits") or [], datetime.date.today().isoformat(), bb.DATA["permits"])
        keys = {s["key"]: s for s in res["steps"]}
        self.papers = [(k, label) for k, label in PAPERS if k in keys]
        done = [s["id"] for s in res["steps"] if s["key"] in self.have or s["key"] not in dict(PAPERS)]
        d = path_rules.door(res["steps"], done)
        self.papers_panel.items = [{"key": k, "label": t(label), "icon": "check" if k in self.have else None, "on": k in self.have, "group": "paper"} for k, label in self.papers]
        n = self.dom_nodes
        n["door_word"].textContent = "Ouvert" if d["open"] else "Ferm\u00e9"
        n["door_word"].classList.toggle("is-open", d["open"])
        short = [t(label) for k, label in self.papers if keys[k]["title"] in d["missing"]]
        n["door_text"].textContent = t("Every paper is there. The door opens!") if d["open"] else t("The door stays closed. Still missing: %s.") % lang.join(short)
        self.shop.set({"type": slug, "sign": d["sign"], "permit": d["permit"], "food": d["food"], "wantsFood": slug in path_rules.FOOD, "lights": d["lights"], "terrace": False, "open": d["open"]})

    def _paper(self, key, **event_args):
        self.have = self.have ^ {key}
        self.draw()
        state.refocus(self.papers_panel, "paper:" + key)

    @handle("type_box", "change")
    def type_box_change(self, **event_args):
        self.draw()

    @handle("shop", "x_part")
    def shop_x_part(self, part, **event_args):
        have = [k for k, _ in self.papers]
        want = {"sign": ["sign"], "permit": ["occupancy", "mapaq"], "lights": ["lease"], "door": ["req", "occupancy", "mapaq"]}.get(part, [])
        todo = [k for k in want if k in have and k not in self.have] or [k for k in want if k in have][:1]
        if todo:
            self._paper(todo[0])

    # ---- the 19 fees
    def _kind(self, key, **event_args):
        self.kind = key
        self.fees()
        state.refocus(self.kind_panel, "kind:" + key)

    def fees(self):
        rows = path_rules.compare("resto" if self.kind == "cafe" else "other", self.kind == "home")
        top = rows[-1]["fee"]
        self.kind_panel.items = [{"key": k, "label": t(label), "on": k == self.kind, "group": "kind"} for k, label in KINDS]
        self.fees_panel.items = [dict(r, pct=100.0 * r["fee"] / top, on=False) for r in rows]
        self.dom_nodes["spread"].textContent = t("%s in %s, %s in %s") % (lang.money(rows[0]["fee"]), rows[0]["name"], lang.money(top), rows[-1]["name"])
        self.dom_nodes["fee_checked"].textContent = t("Checked %s") % lang.date(official.checked("occ"))

    def _play(self, event):
        # Swap the cover for YouTube's privacy-enhanced player only when it's pressed (nothing loads before).
        self.dom_nodes["yt_frame"].innerHTML = (
            '<iframe src="https://www.youtube-nocookie.com/embed/' + YT_VIDEO + '?autoplay=1&rel=0&playsinline=1" '
            'title="Business Buddy video" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" '
            'allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe>')


    def _play_howto(self, event):
        # Swap the cover for YouTube's privacy-enhanced player only when it's pressed (nothing loads before).
        self.dom_nodes["yt_frame_howto"].innerHTML = (
            '<iframe src="https://www.youtube-nocookie.com/embed/' + YT_HOWTO + '?autoplay=1&rel=0&playsinline=1" '
            'title="Business Buddy how-to video" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" '
            'allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe>')