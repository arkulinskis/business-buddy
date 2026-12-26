from anvil import *
from anvil.js import window

from ._anvil_designer import PosterTemplate
from ... import lang, official

t = lang.t
KINDS = {"soon": ("Ouverture prochaine", "Opening soon", "Opening soon"), "open": ("Nous sommes ouverts", "We are open", "We are open"),
         "party": ("Grande ouverture", "Grand opening", "Grand opening"), "closed": ("Fermé aujourd'hui", "Closed today", "Closed today"),
         "hire": ("Nous embauchons", "We are hiring", "We are hiring")}
FIELDS = [("name", "Name of your business", "Nom de votre entreprise"), ("when", "Opening day or hours, in French", "Du lundi au samedi, de 9 h à 18 h"),
          ("where", "Address", "1234, rue Wellington"), ("contact", "Phone or website", "")]


class Poster(PosterTemplate):
    """#poster (anyone): a French-first window poster to print. OQLF: French at least twice the space, equal visibility.
    Nothing is stored or sent. host for Items/Question (answers, answer) and Items/FieldRow (typed)."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.answers = {"kind": args[0] if args and args[0] in KINDS else "soon"}
        self.v = {}
        self.kind_panel.items = [{"key": "kind", "multi": False, "label": t("What does it say?"), "host": self, "opts": [[k, t(v[2])] for k, v in KINDS.items()]}]
        self.fields_panel.items = [{"key": k, "label": t(label), "value": "", "host": self} for k, label, _ in FIELDS]
        self.dom_nodes["link"].setAttribute("href", official.link("oqlf", lang.code()))
        self.draw()

    def answer(self, key, value):
        self.answers[key] = value
        self.draw()

    def typed(self, key, value):
        self.v[key] = value
        self.draw()

    def draw(self):
        n: dict = dict(name=self.dom_nodes["name"], when=self.dom_nodes["when"], where=self.dom_nodes["where"], contact=self.dom_nodes["contact"], fr=self.dom_nodes["fr"], en=self.dom_nodes["en"])
        k = KINDS[self.answers["kind"]]
        n["fr"].textContent, n["en"].textContent = k[0], k[1]
        n["en"].hidden = not self.english.checked
        for key, _, sample in FIELDS:
            v = (self.v.get(key) or "").strip()
            n[key].textContent = v or sample
            n[key].classList.toggle("is-sample", not v)

    @handle("english", "change")
    def english_change(self, **event_args):
        self.draw()

    @handle("print_button", "click")
    def print_button_click(self, **event_args):
        window.print()
