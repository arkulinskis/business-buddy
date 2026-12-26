import json

from anvil import *
import anvil.js
from anvil.js import window

from ._anvil_designer import ShopfrontTemplate
from ... import bb


class Shopfront(ShopfrontTemplate):
    """The little Montréal shop that opens part by part (3D engine: theme/assets/bb-shop.js, window.BBShop).

        shop.set({"type", "sign", "permit", "food", "wantsFood", "lights", "terrace", "open", "name"?})
    A click on a part raises x_part with part = sign | permit | lights | door | terrace: the page does what its own
    button for that part does. Without WebGL the drawn street (bb.street()) stays."""

    def __init__(self, **properties):
        super().__init__(**properties)
        self.dom_nodes["still"].innerHTML = bb.street()
        self._h = None
        window.Reflect.set(self.dom_nodes["stage"], "__shopPick", anvil.js.report_exceptions(self._pick))

    def _pick(self, part, *rest):
        self.raise_event("x_part", part=part)

    def set(self, state):
        text = json.dumps(state)
        if self._h is None:
            self._h = window.BBShop.mount(self.dom_nodes["stage"], text)
        else:
            self._h.set(text)
