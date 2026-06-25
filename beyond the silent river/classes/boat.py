# Boat class — handles passengers, movement animation, and drawing
# Supports variable capacity (Level 1&2: 1 passenger, Level 3: 2 passengers)

import pygame
import math
from utils.constants import (
    BOAT_LEFT_X, BOAT_RIGHT_X, BOAT_Y, BOAT_SPEED,
    C_WHITE, C_BLACK, C_GOLD,
)

# Boat colours
C_BOAT_HULL  = (90,  55, 20)
C_BOAT_PLANK = (65,  38, 12)
C_BOAT_SAIL  = (200, 185, 150)
C_BOAT_MAST  = (70,  45, 15)
C_BOAT_ROPE  = (160, 130, 80)
C_WAKE       = (80,  120, 180)

# Passenger slot offsets (relative to boat centre x, boat y)
# Level 1 & 2: 1 slot, Level 3: 2 slots
PASSENGER_SLOTS_1 = [(0, -32)]
PASSENGER_SLOTS_2 = [(-36, -30), (36, -30)]


class Boat:
    """
    Sampan that ferries entities across the river.

    Attributes:
        side        (str)  : Current shore — 'left' | 'right'
        x           (float): Current animated x position
        passengers  (list) : Entities currently on boat (excludes ferryman)
        moving      (bool) : True during crossing animation
        capacity    (int)  : Max non-ferryman passengers (1 or 2)
    """

    def __init__(self, capacity: int = 1):
        self.capacity    = capacity
        self.side        = "left"
        self.x           = float(BOAT_LEFT_X)
        self.y           = float(BOAT_Y)
        self.target_x    = self.x
        self.moving      = False
        self.passengers  = []

        # visual
        self._wake_t     = 0.0
        self._rock_t     = 0.0
        self._rock_angle = 0.0
        self._trail      = []

    #Properties

    @property
    def left_x(self):   return float(BOAT_LEFT_X)

    @property
    def right_x(self):  return float(BOAT_RIGHT_X)

    @property
    def is_full(self):  return len(self.passengers) >= self.capacity

    @property
    def dest_side(self):
        return "right" if self.side == "left" else "left"

    @property
    def passenger_slots(self):
        return PASSENGER_SLOTS_2 if self.capacity >= 2 else PASSENGER_SLOTS_1

    #Boarding

    def can_board(self, entity) -> bool:
        return (
            not self.moving
            and not entity.is_ferryman
            and entity.side == self.side
            and not self.is_full
        )

    def board(self, entity):
        entity.side = "boat"
        if entity not in self.passengers:
            self.passengers.append(entity)

    def unboard(self, entity):
        entity.side = self.side
        if entity in self.passengers:
            self.passengers.remove(entity)

    # Sailing

    def start_crossing(self, ferryman) -> bool:
        """Begin crossing animation. Returns False if already moving."""
        if self.moving:
            return False
        self.moving   = True
        self.target_x = self.right_x if self.side == "left" else self.left_x
        ferryman.side = "boat"
        for p in self.passengers:
            p.side = "boat"
        return True

    def arrive(self, ferryman):
        """Land boat and all passengers on destination shore."""
        dest          = self.dest_side
        self.side     = dest
        ferryman.side = dest
        for p in self.passengers:
            if p.side == "boat":
                p.side = dest
        self.passengers.clear()

    #Update

    def update(self, particle_system=None) -> bool:
        """
        Advance animation one frame.
        Returns True on the frame the boat arrives.
        """
        self._rock_t     += 0.04
        self._rock_angle  = math.sin(self._rock_t) * 2.5
        self._wake_t     += 0.06

        just_arrived = False

        if self.moving:
            diff = self.target_x - self.x
            step = BOAT_SPEED if diff > 0 else -BOAT_SPEED

            if abs(diff) <= BOAT_SPEED:
                self.x       = self.target_x
                self.moving  = False
                just_arrived = True
                self._trail.clear()
            else:
                self.x += step
                if particle_system:
                    particle_system.spawn_trail(
                        self.x, self.y + 18, C_WAKE, count=3)
                self._trail.append([self.x, self.y + 20, 180])

        # fade trail
        for t in self._trail[:]:
            t[2] -= 8
            if t[2] <= 0:
                self._trail.remove(t)

        return just_arrived

    #Draw

    def draw(self, surf: pygame.Surface):
        cx = int(self.x)
        cy = int(self.y)

        # wake trail dots
        for tx, ty, ta in self._trail:
            s = pygame.Surface((20, 8), pygame.SRCALPHA)
            pygame.draw.ellipse(s, (*C_WAKE, max(0, ta)), (0, 0, 20, 8))
            surf.blit(s, (int(tx) - 10, int(ty) - 4))

        # rotated boat surface for rocking effect
        w = 140 if self.capacity == 1 else 170
        surf_w = w + 60
        boat_surf = pygame.Surface((surf_w, 160), pygame.SRCALPHA)
        bx = surf_w // 2   # always centre of surface
        by = 100

        self._draw_hull(boat_surf, bx, by, w)
        self._draw_mast_sail(boat_surf, bx, by)
        self._draw_capacity_dots(boat_surf, bx, by)

        rotated = pygame.transform.rotate(boat_surf, -self._rock_angle)
        rw, rh  = rotated.get_size()
        surf.blit(rotated, (cx - rw // 2, cy - rh // 2))

        # wake ripples
        self._draw_wake_ripples(surf, cx, cy + 22)

    def _draw_hull(self, surf, cx, cy, w=140):
        h = 44
        hull_pts = [
            (cx - w//2,      cy - h//4),
            (cx + w//2,      cy - h//4),
            (cx + w//2 - 14, cy + h//2),
            (cx - w//2 + 14, cy + h//2),
        ]
        pygame.draw.polygon(surf, C_BOAT_HULL,  hull_pts)
        pygame.draw.polygon(surf, C_BOAT_PLANK, hull_pts, 3)

        # plank lines
        for i in range(1, 4):
            yp = cy - h//4 + i * (h * 3//4) // 4
            pygame.draw.line(surf, C_BOAT_PLANK,
                             (cx - w//2 + 4, yp),
                             (cx + w//2 - 4, yp), 2)

    def _draw_mast_sail(self, surf, cx, cy):
        mast_top = cy - 72

        #Main mast (right)
        pygame.draw.line(surf, C_BOAT_MAST, (cx + 10, cy - 18), (cx + 10, mast_top), 4)

        sail_pts = [
            (cx + 10, mast_top),
            (cx + 54, mast_top + 26),
            (cx + 10, cy - 18),
        ]
        pygame.draw.polygon(surf, C_BOAT_SAIL, sail_pts)
        pygame.draw.polygon(surf, C_BOAT_MAST, sail_pts, 2)

        pygame.draw.line(surf, C_BOAT_ROPE,
                         (cx + 10, mast_top), (cx - 36, cy - 18), 2)

        # flag 1 — gold
        flag_pts = [
            (cx + 10, mast_top),
            (cx + 28, mast_top + 7),
            (cx + 10, mast_top + 14),
        ]
        pygame.draw.polygon(surf, C_GOLD, flag_pts)

        #Second mast (left) — Level 3 only
        if self.capacity >= 2:
            mast2_top = cy - 52
            pygame.draw.line(surf, C_BOAT_MAST,
                             (cx - 24, cy - 18), (cx - 24, mast2_top), 3)

            sail2_pts = [
                (cx - 24, mast2_top),
                (cx + 10, mast2_top + 20),
                (cx - 24, cy - 18),
            ]
            pygame.draw.polygon(surf, C_BOAT_SAIL, sail2_pts)
            pygame.draw.polygon(surf, C_BOAT_MAST, sail2_pts, 2)

            # flag 2 — white
            flag2_pts = [
                (cx - 24, mast2_top),
                (cx - 8,  mast2_top + 6),
                (cx - 24, mast2_top + 12),
            ]
            pygame.draw.polygon(surf, (240, 240, 240), flag2_pts)

    def _draw_capacity_dots(self, surf, cx, cy):
        """Gold dots show passenger slots — filled = occupied."""
        slots = self.passenger_slots
        for i, (ox, _) in enumerate(slots):
            dot_x  = cx + ox // 2
            dot_y  = cy - 10
            filled = i < len(self.passengers)
            col    = C_GOLD if filled else (50, 30, 10)
            pygame.draw.circle(surf, col,          (dot_x, dot_y), 5)
            pygame.draw.circle(surf, C_BOAT_PLANK, (dot_x, dot_y), 5, 1)

    def _draw_wake_ripples(self, surf, cx, cy):
        for i in range(3):
            phase  = (self._wake_t + i * 0.7) % (math.pi * 2)
            radius = 20 + i * 18 + math.sin(phase) * 6
            alpha  = max(0, int(120 - i * 35 - math.sin(phase) * 20))
            s = pygame.Surface((int(radius*2+4), int(radius*0.5+4)), pygame.SRCALPHA)
            pygame.draw.ellipse(s, (*C_WAKE, alpha),
                                (2, 2, int(radius*2), int(radius*0.5)), 2)
            surf.blit(s, (cx - int(radius) - 2, cy - int(radius*0.25) - 2))

    #Passenger positions

    def get_passenger_positions(self) -> list[tuple[int, int]]:
        """Returns (x, y) draw positions for each passenger slot."""
        slots = self.passenger_slots
        return [
            (int(self.x) + ox, int(self.y) + oy)
            for ox, oy in slots
        ]

    #Reset

    def reset(self):
        self.side       = "left"
        self.x          = self.left_x
        self.target_x   = self.x
        self.moving     = False
        self.passengers = []
        self._trail.clear()
        self._rock_t    = 0.0

    def __repr__(self):
        return (f"<Boat side={self.side} cap={self.capacity} "
                f"passengers={[p.name for p in self.passengers]} "
                f"moving={self.moving}>")