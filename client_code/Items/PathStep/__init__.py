from anvil import *
from anvil.js import window

from ._anvil_designer import PathStepTemplate
from ... import lang, official, router

t = lang.t


def fill_list(node, texts):
    node.innerHTML = ""
    for x in texts:
        li = window.document.createElement("li")
        li.textContent = x
        node.appendChild(li)
    node.hidden = not texts


class PathStep(PathStepTemplate):
    """Permit path: one step. item = {s (a step from path_rules.build), n, host (the Path page), st (path_rules.status)}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        s, n = self.item["s"], self.dom_nodes
        self.host = self.item["host"]
        n["num"].textContent = str(self.item["n"])
        n["title"].textContent, n["fr"].textContent = s["title"], s["fr"]
        n["cost"].textContent = s["cost"] + (" " + s["date_note"] if s["date_note"] else "")
        for k in ("wait", "who", "why"):
            n[k].textContent = s[k]
        n["check"].setAttribute("aria-label", t("Done: %s") % s["title"])
        fill_list(n["notes"], s["notes"])
        fill_list(n["docs"], s["docs"])
        n["docs_box"].hidden = not s["docs"]
        if s["src"]:
            n["link"].setAttribute("href", official.link(s["src"], lang.code()))
            n["checked"].textContent = t("Checked %s") % lang.date(official.checked(s["src"], self.host.checks))
        else:
            n["link"].hidden = n["checked"].hidden = True
        if s["topic"] and lang.code() == "en":
            n["topic"].hidden = False
            n["topic"].setAttribute("href", router.href("topic", s["topic"]))
        self.draw(self.item["st"])

    def draw(self, st):
        s, n = self.item["s"], self.dom_nodes
        on = self.host.is_done(s)
        n["check"].checked = on
        n["row"].classList.toggle("is-done", on)
        waits = [x["title"] for x in self.host.res["steps"] if x["key"] in s["needs"] and x["key"] not in st["done"]]
        n["row"].classList.toggle("is-waiting", bool(waits) and not on)
        n["blocked"].hidden = not waits or on
        n["blocked"].textContent = (t("First: %s.") % ", ".join(waits)) if waits else ""

    def changed(self, event):
        self.host.tick(self.item["s"], bool(self.dom_nodes["check"].checked))

    def show(self):
        n = self.dom_nodes
        n["row"].scrollIntoView({"block": "center"})
        n["title"].focus()
