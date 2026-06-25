# Level class — entities, ferryman logic, conflict checking, hint system
# Supports variable boat capacity (Level 3: 2 passengers)

import pygame
import math
from utils.constants import (
    LEVEL_CONFIG, CONFLICT_PAIR_KEYS,
    LAND_WIDTH, RIVER_X2, SCREEN_WIDTH, SCREEN_HEIGHT, LAND_Y,
    C_WHITE, C_GOLD, C_RED, C_BLACK, C_BLOOD_RED,
    C_DARK_PANEL, C_PANEL_BORDER,
)
from classes.entity import create_entity, Entity
from classes.boat   import Boat


#Shore slot positions
_LEFT_CX  = LAND_WIDTH // 2
_RIGHT_CX = RIVER_X2 + LAND_WIDTH // 2

# 2-column layout to avoid overlap (sprite SIZE=72, need ~90px gap)
# Col A = left side of shore, Col B = right side
_LA = _LEFT_CX - 30    # left shore col A
_LB = _LEFT_CX + 30    # left shore col B (for 4-5 entities)
_RA = _RIGHT_CX - 30
_RB = _RIGHT_CX + 30

# Slots: up to 5 entities, spread across 2 columns
# Level 1: 2 non-ferryman → single column
# Level 2: 3 non-ferryman → single column
# Level 3: 4 non-ferryman → 2 columns
LEFT_SLOTS = [
    (_LEFT_CX, 235),   # slot 0 — centre (1 entity)
    (_LEFT_CX, 235),   # slot 1 — will be recalculated dynamically
    (_LEFT_CX, 235),   # slot 2
    (_LEFT_CX, 235),   # slot 3
    (_LEFT_CX, 235),   # slot 4
]
RIGHT_SLOTS = [
    (_RIGHT_CX, 235),
    (_RIGHT_CX, 235),
    (_RIGHT_CX, 235),
    (_RIGHT_CX, 235),
    (_RIGHT_CX, 235),
]

def get_slots(cx: int, count: int) -> list[tuple[int,int]]:
    """
    Returns (x, y) positions for `count` entities on a shore.
    Shore width = 210px, cx = 105. Keep x within ±50 of cx.
    """
    if count == 1:
        return [(cx, 270)]
    elif count == 2:
        return [(cx, 230), (cx, 340)]
    elif count == 3:
        return [(cx, 210), (cx, 310), (cx, 410)]
    elif count == 4:
        return [
            (cx - 44, 220), (cx + 44, 220),
            (cx - 44, 340), (cx + 44, 340),
        ]
    else:  # 5
        return [
            (cx - 44, 200), (cx + 44, 200),
            (cx - 44, 305), (cx + 44, 305),
            (cx,      410),
        ]


class Level:
    """
    One playable level of Beyond the Silent River.

    Key design:
    - One ferryman entity controls the boat
    - Ferryman always crosses with the boat
    - Other entities cross one (or two in L3) at a time
    - Conflict triggers when ferryman is absent from a shore
      that has a dangerous pair
    - Hint can be toggled by player

    Attributes:
        num          (int)        : Level number 1/2/3
        cfg          (dict)       : Level config from constants
        entities     (dict)       : name → Entity
        ferryman     (Entity)     : The boat operator
        boat         (Boat)       : The sampan
        timer        (float)      : Seconds remaining
        moves        (int)        : Crossings made
        state        (str)        : 'playing'|'paused'|'win'|'lose'
        lose_msg     (dict)       : {en, bm} lose reason message
        show_hint    (bool)       : Whether hint panel is visible
    """

    def __init__(self, level_num: int):
        cfg              = LEVEL_CONFIG[level_num]
        self.num         = level_num
        self.cfg         = cfg
        self.time_limit  = float(cfg["timer"])
        self.timer       = self.time_limit
        self.moves       = 0
        self.state       = "playing"
        self.lose_msg    = {"en": "", "bm": ""}
        self.show_hint   = False
        self.selected    : str | None = None

        # build entities
        self.entities: dict[str, Entity] = {}
        for name in cfg["entities"]:
            e       = create_entity(name)
            e.side  = "left"
            self.entities[name] = e

        # ferryman reference
        fw_name      = cfg["ferryman"]
        self.ferryman = self.entities[fw_name]
        self.ferryman.is_ferryman = True

        # boat with correct capacity
        self.boat = Boat(capacity=cfg["boat_capacity"])

        # conflict list
        self.conflicts: list[tuple] = cfg["conflicts"]

    #Helpers

    def non_ferryman(self) -> list[Entity]:
        return [e for e in self.entities.values() if not e.is_ferryman]

    def entities_on(self, side: str) -> list[Entity]:
        return [e for e in self.entities.values() if e.side == side]

    def non_ferryman_on(self, side: str) -> list[Entity]:
        return [e for e in self.non_ferryman() if e.side == side]

    #Conflict detection

    def check_conflicts(self) -> dict | None:
        """
        Only check LEFT shore for illegal pairs when ferryman is absent.
        Right shore = destination = everyone is safe there already.
        Ferryman on boat = still crossing = skip check.
        """
        # ferryman still on boat = crossing = no check yet
        if self.ferryman.side == "boat":
            return None

        # only check left shore
        if self.ferryman.side == "left":
            return None  # ferryman is here, everyone safe

        # ferryman is on right — check left shore only
        names_here = {e.name for e in self.non_ferryman_on("left")}

        for a, b in self.conflicts:
            if a in names_here and b in names_here:
                key = CONFLICT_PAIR_KEYS.get((a, b)) or \
                      CONFLICT_PAIR_KEYS.get((b, a))
                if key:
                    msg = self.cfg["conflict_messages"].get(key)
                    if msg:
                        return msg
                return {
                    "en": f"{a} and {b} were left alone!",
                    "bm": f"{a} dan {b} ditinggalkan bersendirian!",
                }
        return None

    def check_win(self) -> bool:
        return all(e.side == "right" for e in self.entities.values())

    #Selection & boarding

    def try_select(self, name: str):
        """
        Click on entity on current boat side:
        - If not selected → select it
        - If already selected → board it (if boat not full)
        - Deselects previous selection
        """
        entity = self.entities.get(name)
        if not entity or self.boat.moving:
            return
        if entity.is_ferryman:
            return
        if entity.side != self.boat.side:
            return

        # deselect old
        if self.selected and self.selected in self.entities:
            self.entities[self.selected].selected = False

        if self.selected == name:
            # second click → board
            self._board(name)
        else:
            self.selected     = name
            entity.selected   = True

    def _board(self, name: str):
        """Board entity onto boat."""
        entity = self.entities[name]
        if self.boat.can_board(entity):
            self.boat.board(entity)
        entity.selected = False
        self.selected   = None

    def board_all_selected(self):
        """Board currently selected entity before sailing."""
        if self.selected:
            self._board(self.selected)

    def try_unboard(self, name: str):
        """Unboard entity from boat back to current shore."""
        entity = self.entities.get(name)
        if (entity and entity.side == "boat"
                and not entity.is_ferryman
                and not self.boat.moving):
            self.boat.unboard(entity)
            if self.selected == name:
                self.selected = None

    #Sailing

    def sail(self) -> bool:
        """
        Attempt to sail.
        1. Board selected entity (if any)
        2. Start crossing (ferryman always goes)
        Returns True if sailing started.
        """
        if self.state != "playing" or self.boat.moving:
            return False

        self.board_all_selected()

        ok = self.boat.start_crossing(self.ferryman)
        if ok:
            self.moves += 1
        return ok

    #Update

    def update(self, dt_ms: float, particle_system=None) -> str:
        """
        Advance one frame.
        Returns: 'none' | 'arrive' | 'win' | 'lose'
        """
        if self.state != "playing":
            return "none"

        # tick timer
        self.timer = max(0.0, self.timer - dt_ms / 1000.0)

        # animate entities
        for e in self.entities.values():
            e.update()

        # animate boat
        just_arrived = self.boat.update(particle_system)

        if just_arrived:
            self.boat.arrive(self.ferryman)

            # check conflict
            msg = self.check_conflicts()
            if msg:
                self.state    = "lose"
                self.lose_msg = msg
                return "lose"

            if self.check_win():
                self.state = "win"
                return "win"

            return "arrive"

        # time up
        if self.timer <= 0:
            self.state    = "lose"
            self.lose_msg = {
                "en": "You ran out of time!",
                "bm": "Masa telah tamat!",
            }
            return "lose"

        return "none"

    #Hint toggle

    def toggle_hint(self):
        self.show_hint = not self.show_hint

    #Pause / Resume

    def pause(self):
        if self.state == "playing":
            self.state = "paused"

    def resume(self):
        if self.state == "paused":
            self.state = "playing"

    #Layout: assign draw positions

    def assign_positions(self):
        """Assign draw_x / draw_y every frame based on entity side."""
        left_q  = [e for e in self.non_ferryman() if e.side == "left"]
        right_q = [e for e in self.non_ferryman() if e.side == "right"]
        boat_q  = [e for e in self.non_ferryman() if e.side == "boat"]

        # dynamic slots — spread based on count to avoid overlap
        left_slots  = get_slots(_LEFT_CX,  len(left_q))
        right_slots = get_slots(_RIGHT_CX, len(right_q))

        for i, e in enumerate(left_q):
            e.draw_x, e.draw_y = left_slots[i]

        for i, e in enumerate(right_q):
            e.draw_x, e.draw_y = right_slots[i]

        # boat passengers
        positions = self.boat.get_passenger_positions()
        for i, e in enumerate(boat_q):
            if i < len(positions):
                e.draw_x, e.draw_y = positions[i]
            else:
                e.draw_x = int(self.boat.x)
                e.draw_y = int(self.boat.y) - 28

        # ferryman position — always at bottom of shore
        fw = self.ferryman
        if fw.side == "left":
            fw.draw_x = _LEFT_CX
            fw.draw_y = SCREEN_HEIGHT - 70
        elif fw.side == "right":
            fw.draw_x = _RIGHT_CX
            fw.draw_y = SCREEN_HEIGHT - 70
        else:  # on boat
            fw.draw_x = int(self.boat.x)
            fw.draw_y = int(self.boat.y) - 50

    #Draw

    def draw(self, surf: pygame.Surface,
             font_small: pygame.font.Font,
             font_body:  pygame.font.Font,
             lang:       str = "en"):
        self.assign_positions()
        self.boat.draw(surf)

        # draw non-ferryman first, ferryman on top
        for e in self.non_ferryman():
            e.draw(surf, font_small, lang)
        self.ferryman.draw(surf, font_small, lang)

        self._draw_timer_bar(surf)

        if self.show_hint:
            self._draw_hint_panel(surf, font_small, font_body, lang)

    def _draw_timer_bar(self, surf: pygame.Surface):
        bar_w = 400
        bar_h = 12
        bar_x = (SCREEN_WIDTH - bar_w) // 2
        bar_y = SCREEN_HEIGHT - 18
        pct   = self.timer / self.time_limit

        pygame.draw.rect(surf, (40, 20, 60),
                         (bar_x, bar_y, bar_w, bar_h), border_radius=6)
        fill_w = int(bar_w * pct)
        col = (C_GOLD   if pct > 0.5
               else C_RED if pct > 0.25
               else (180, 0, 0))
        if fill_w > 0:
            pygame.draw.rect(surf, col,
                             (bar_x, bar_y, fill_w, bar_h), border_radius=6)
        pygame.draw.rect(surf, (120, 80, 180),
                         (bar_x, bar_y, bar_w, bar_h), 2, border_radius=6)

    def _draw_hint_panel(self, surf: pygame.Surface,
                         font_small: pygame.font.Font,
                         font_body:  pygame.font.Font,
                         lang:       str):
        """Semi-transparent hint panel on right side of screen."""
        pw, ph = 300, 220
        px     = SCREEN_WIDTH - pw - 10
        py     = LAND_Y + 10

        # panel background
        panel = pygame.Surface((pw, ph), pygame.SRCALPHA)
        panel.fill((*C_DARK_PANEL, 220))
        surf.blit(panel, (px, py))
        pygame.draw.rect(surf, C_GOLD, (px, py, pw, ph), 2, border_radius=8)

        # title
        title = font_body.render(
            "💡 Petunjuk" if lang == "bm" else "💡 Hint", True, C_GOLD)
        surf.blit(title, (px + pw//2 - title.get_width()//2, py + 10))
        pygame.draw.line(surf, C_GOLD,
                         (px + 10, py + 36), (px + pw - 10, py + 36), 1)

        # hint text (word wrap)
        hint_text = self.cfg.get(f"hint_{lang}", self.cfg.get("hint_en", ""))
        words     = hint_text.split()
        lines     = []
        line      = ""
        for word in words:
            test = line + (" " if line else "") + word
            if font_small.size(test)[0] < pw - 24:
                line = test
            else:
                if line:
                    lines.append(line)
                line = word
        if line:
            lines.append(line)

        for i, ln in enumerate(lines[:6]):
            lbl = font_small.render(ln, True, C_WHITE)
            surf.blit(lbl, (px + 12, py + 46 + i * 22))

        # close hint instruction
        close = font_small.render(
            "H = tutup" if lang == "bm" else "H = close", True, (120, 100, 160))
        surf.blit(close, (px + pw - close.get_width() - 10, py + ph - 22))

    #Info properties

    @property
    def time_elapsed(self) -> float:
        return self.time_limit - self.timer

    @property
    def name(self) -> dict:
        return {"en": self.cfg["name_en"], "bm": self.cfg["name_bm"]}

    @property
    def subtitle(self) -> dict:
        return {"en": self.cfg["subtitle_en"], "bm": self.cfg["subtitle_bm"]}

    @property
    def win_msg(self) -> dict:
        return {"en": self.cfg["win_en"], "bm": self.cfg["win_bm"]}

    def __repr__(self):
        return (f"<Level {self.num} state={self.state} "
                f"moves={self.moves} timer={self.timer:.1f}>")