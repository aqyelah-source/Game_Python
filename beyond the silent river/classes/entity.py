# Entity base class + all character subclasses
# Sprites loaded from assets

import pygame
import math
import os

from utils.constants import (
    C_WHITE, C_BLACK, C_GOLD, C_SCORE_GOLD,
    DISPLAY_NAMES,
)

#Image cache (load once, reuse)
_IMG_CACHE: dict[str, pygame.Surface] = {}
_ASSETS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                            "assets", "images")

def _load_img(filename: str, size: int) -> pygame.Surface:
    """Load and scale image, with fallback coloured circle."""
    key = f"{filename}_{size}"
    if key in _IMG_CACHE:
        return _IMG_CACHE[key]

    path = os.path.join(_ASSETS_DIR, filename)
    try:
        img = pygame.image.load(path).convert_alpha()
        img = pygame.transform.scale(img, (size, size))
    except Exception:
        # fallback — coloured circle if image missing
        img = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.circle(img, (180, 60, 200), (size//2, size//2), size//2)
        font = pygame.font.SysFont("arial", max(8, size//4))
        lbl  = font.render(filename[:3], True, C_WHITE)
        img.blit(lbl, (size//2 - lbl.get_width()//2,
                       size//2 - lbl.get_height()//2))

    _IMG_CACHE[key] = img
    return img


# Base Entity

class Entity:
    """
    Base class for all game entities.
    Loads sprite from PNG file.

    Attributes:
        name        (str)  : Entity identifier key
        img_file    (str)  : PNG filename in assets/images/
        side        (str)  : 'left' | 'right' | 'boat'
        is_ferryman (bool) : True if this entity drives the boat
        selected    (bool) : Highlighted for boarding
    """

    IMG_FILE = "ustaz.png"   # override in subclass
    SIZE     = 72            # sprite display size (pixels)

    def __init__(self, name: str):
        self.name        = name
        self.side        = "left"
        self.is_ferryman = False
        self.selected    = False
        self._hover      = False
        self.draw_x      = 0
        self.draw_y      = 0
        self.size        = self.SIZE // 2   # collision radius
        self._float_t    = 0.0
        self._float_off  = 0.0
        self._img        = None             # loaded lazily

    def _get_img(self) -> pygame.Surface:
        if self._img is None:
            self._img = _load_img(self.IMG_FILE, self.SIZE)
        return self._img

    #Properties
    @property
    def on_boat(self):  return self.side == "boat"
    @property
    def on_left(self):  return self.side == "left"
    @property
    def on_right(self): return self.side == "right"

    #Update
    def update(self, dt=1):
        self._float_t   += 0.05
        self._float_off  = math.sin(self._float_t) * 3

    def set_hover(self, mx, my):
        self._hover = math.hypot(mx - self.draw_x,
                                 my - self.draw_y) < self.size + 8

    #Draw
    def draw(self, surf: pygame.Surface,
             font_small: pygame.font.Font,
             lang: str = "en"):
        img = self._get_img()
        s   = self.SIZE
        cy  = int(self.draw_y + self._float_off)
        cx  = int(self.draw_x)

        # selection glow ring
        if self.selected:
            pulse_r = self.size + 10 + int(math.sin(self._float_t * 3) * 3)
            glow = pygame.Surface((pulse_r*2+4, pulse_r*2+4), pygame.SRCALPHA)
            pygame.draw.circle(glow, (*C_GOLD, 120),
                               (pulse_r+2, pulse_r+2), pulse_r, 4)
            surf.blit(glow, (cx - pulse_r - 2, cy - pulse_r - 2))
            pygame.draw.circle(surf, C_GOLD, (cx, cy), self.size + 6, 3)

        elif self._hover:
            pygame.draw.circle(surf, C_WHITE, (cx, cy), self.size + 5, 2)

        # sprite centred at (cx, cy)
        surf.blit(img, (cx - s//2, cy - s//2))

        # name label below sprite
        display = DISPLAY_NAMES.get(self.name, {}).get(lang, self.name)
        col     = C_SCORE_GOLD if self.selected else C_WHITE
        lbl     = font_small.render(display, True, col)

        # small dark shadow for readability
        shd = font_small.render(display, True, C_BLACK)
        surf.blit(shd, (cx - lbl.get_width()//2 + 1,
                        cy + s//2 + 5))
        surf.blit(lbl, (cx - lbl.get_width()//2,
                        cy + s//2 + 4))

    def __repr__(self):
        return f"<{self.name}@{self.side}>"


# LEVEL 1

class Ustaz(Entity):
    IMG_FILE = "ustaz.png"
    SIZE     = 72
    def __init__(self, name="Ustaz"):
        super().__init__(name)
        self.is_ferryman = True
        self.size = 32


class Pocong(Entity):
    IMG_FILE = "pocong.png"
    SIZE     = 72
    def __init__(self):
        super().__init__("Pocong")
        self.size = 32


class BudakKampung(Entity):
    IMG_FILE = "girl.png"
    SIZE     = 72
    def __init__(self):
        super().__init__("BudakKampung")
        self.size = 32


# LEVEL 2

class TokBatin(Entity):
    IMG_FILE = "tok_batin.png"
    SIZE     = 72
    def __init__(self):
        super().__init__("TokBatin")
        self.is_ferryman = True
        self.size = 32


class BudakSesat(Entity):
    IMG_FILE = "girl.png"
    SIZE     = 72
    def __init__(self):
        super().__init__("BudakSesat")
        self.size = 32


class Bunian(Entity):
    IMG_FILE = "bunian.png"
    SIZE     = 72
    def __init__(self):
        super().__init__("Bunian")
        self.size = 32


class Harimau(Entity):
    IMG_FILE = "lion.png"
    SIZE     = 72
    def __init__(self):
        super().__init__("Harimau")
        self.size = 32


# LEVEL 3

class Penyewa(Entity):
    IMG_FILE = "girl.png"
    SIZE     = 60
    def __init__(self):
        super().__init__("Penyewa")
        self.size = 28


class PenjagaRumah(Entity):
    IMG_FILE = "housekeeper.png"
    SIZE     = 60
    def __init__(self):
        super().__init__("PenjagaRumah")
        self.size = 28


class NenekTua(Entity):
    IMG_FILE = "old_women.png"
    SIZE     = 60
    def __init__(self):
        super().__init__("NenekTua")
        self.size = 28


class HantuRaya(Entity):
    IMG_FILE = "hantu_raya.png"
    SIZE     = 60
    def __init__(self):
        super().__init__("HantuRaya")
        self.size = 28


# Factory

def create_entity(name: str) -> Entity:
    mapping = {
        "Ustaz"        : Ustaz,
        "Pocong"       : Pocong,
        "BudakKampung" : BudakKampung,
        "TokBatin"     : TokBatin,
        "BudakSesat"   : BudakSesat,
        "Bunian"       : Bunian,
        "Harimau"      : Harimau,
        "Penyewa"      : Penyewa,
        "PenjagaRumah" : PenjagaRumah,
        "NenekTua"     : NenekTua,
        "HantuRaya"    : HantuRaya,
    }
    if name not in mapping:
        raise ValueError(f"Unknown entity: '{name}'")
    return mapping[name]()