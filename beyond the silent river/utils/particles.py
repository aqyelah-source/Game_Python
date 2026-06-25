# Particle system for visual effects (win, lose, fog, countdown flash)

import pygame
import random
import math


class Particle:
    """A single particle with position, velocity, life, and colour."""

    def __init__(self, x, y, dx, dy, life, color, size=4, gravity=0.1, fade=True):
        self.x        = float(x)
        self.y        = float(y)
        self.dx       = dx
        self.dy       = dy
        self.life     = life
        self.max_life = life
        self.color    = color
        self.size     = size
        self.gravity  = gravity
        self.fade     = fade

    def update(self):
        self.x    += self.dx
        self.y    += self.dy
        self.dy   += self.gravity
        self.life -= 1

    @property
    def alive(self):
        return self.life > 0

    @property
    def alpha(self):
        if not self.fade:
            return 255
        return max(0, int(255 * self.life / self.max_life))

    def draw(self, surf):
        if not self.alive:
            return
        r = max(1, int(self.size * self.life / self.max_life))
        s = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
        pygame.draw.circle(s, (*self.color, self.alpha), (r, r), r)
        surf.blit(s, (int(self.x) - r, int(self.y) - r))


class ParticleSystem:
    """Manages a collection of particles and provides spawn helpers."""

    def __init__(self):
        self.particles: list[Particle] = []

    #Core 

    def update(self):
        for p in self.particles[:]:
            p.update()
            if not p.alive:
                self.particles.remove(p)

    def draw(self, surf):
        for p in self.particles:
            p.draw(surf)

    def clear(self):
        self.particles.clear()

    # Spawn helpers 

    def spawn_explosion(self, x, y, color, count=60, speed_range=(1, 7),
                        life_range=(30, 80), size=5, gravity=0.15):
        """Burst in all directions — win / lose effect."""
        for _ in range(count):
            angle = random.uniform(0, math.tau)
            speed = random.uniform(*speed_range)
            life  = random.randint(*life_range)
            sz    = random.uniform(size * 0.5, size * 1.5)
            col   = (
                min(255, max(0, color[0] + random.randint(-30, 30))),
                min(255, max(0, color[1] + random.randint(-30, 30))),
                min(255, max(0, color[2] + random.randint(-30, 30))),
            )
            self.particles.append(Particle(
                x, y,
                math.cos(angle) * speed,
                math.sin(angle) * speed - random.uniform(0, 3),
                life, col, sz, gravity
            ))

    def spawn_fog(self, x, y, color=(180, 180, 220), count=8,
                  width=200, drift_x=0.3):
        """Slow drifting fog wisps — ambient river effect."""
        for _ in range(count):
            ox = random.randint(-width // 2, width // 2)
            self.particles.append(Particle(
                x + ox, y + random.randint(-10, 10),
                random.uniform(-drift_x, drift_x),
                random.uniform(-0.4, -0.1),
                random.randint(60, 120),
                color,
                size=random.randint(6, 16),
                gravity=0.0,
                fade=True,
            ))

    def spawn_countdown_flash(self, color, count=80):
        """Particles fly outward from screen centre on each count."""
        cx = 960 // 2
        cy = 600 // 2
        for _ in range(count):
            angle = random.uniform(0, math.tau)
            speed = random.uniform(3, 12)
            self.particles.append(Particle(
                cx, cy,
                math.cos(angle) * speed,
                math.sin(angle) * speed,
                random.randint(20, 50),
                color,
                size=random.randint(4, 9),
                gravity=0.05,
            ))

    def spawn_trail(self, x, y, color, count=5):
        """Small trail particles — boat movement wake."""
        for _ in range(count):
            self.particles.append(Particle(
                x + random.randint(-8, 8),
                y + random.randint(-4, 4),
                random.uniform(-0.5, 0.5),
                random.uniform(-0.8, 0.2),
                random.randint(10, 25),
                color,
                size=random.randint(2, 5),
                gravity=0.02,
            ))

    def spawn_lose_drip(self, x, y, count=30):
        """Blood-red drips falling down — game over effect."""
        for _ in range(count):
            self.particles.append(Particle(
                x + random.randint(-60, 60),
                y,
                random.uniform(-0.5, 0.5),
                random.uniform(2, 6),
                random.randint(40, 70),
                (random.randint(140, 200), 0, 0),
                size=random.randint(3, 7),
                gravity=0.3,
                fade=True,
            ))

    def spawn_sparkle(self, x, y, color=(255, 220, 80), count=20):
        """Upward sparkles — level complete celebration."""
        for _ in range(count):
            self.particles.append(Particle(
                x + random.randint(-40, 40),
                y,
                random.uniform(-1.5, 1.5),
                random.uniform(-5, -1),
                random.randint(30, 60),
                color,
                size=random.randint(3, 6),
                gravity=0.08,
            ))

    @property
    def count(self):
        return len(self.particles)
    