# Entry point — init pygame, fonts, sounds, run game loop

import pygame
import sys
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from utils.constants      import SCREEN_WIDTH, SCREEN_HEIGHT, FPS, TITLE
from classes.game_manager import GameManager

# Fonts

def load_fonts():
    # Use Arial bold — cleaner and more readable than Impact
    display = ["arial", "calibri", "segoeui", "freesans"]
    body    = ["segoeui", "calibri", "arial", "freesans", "dejavusans"]

    def best(candidates, size, bold=False):
        for name in candidates:
            try:
                f = pygame.font.SysFont(name, size, bold=bold)
                if f: return f
            except Exception:
                pass
        return pygame.font.Font(None, size)

    return (
        best(display, 46, bold=True),   # font_big   — titles
        best(display, 28, bold=True),   # font_title — level names
        best(body,    22),              # font_body  — body text
        best(body,    16),              # font_small — labels
    )


# Asset folders

def ensure_folders():
    for folder in ["assets/images", "assets/sounds"]:
        os.makedirs(os.path.join(BASE_DIR, folder), exist_ok=True)


# Sounds

def load_sounds():
    """Load MP3 sound files from assets/sounds/"""
    sounds = {
        "background" : None,
        "gameover"   : None,
    }
    sounds_dir = os.path.join(BASE_DIR, "assets", "sounds")

    # background music
    bg_path = os.path.join(sounds_dir, "background_sound.mp3")
    if os.path.exists(bg_path):
        try:
            pygame.mixer.music.load(bg_path)
            pygame.mixer.music.set_volume(0.5)
            pygame.mixer.music.play(-1)   # -1 = loop forever
        except Exception as e:
            print(f"Could not load background music: {e}")

    # game over sfx
    go_path = os.path.join(sounds_dir, "sound_GameOver.mp3")
    if os.path.exists(go_path):
        try:
            sounds["gameover"] = pygame.mixer.Sound(go_path)
            sounds["gameover"].set_volume(0.8)
        except Exception as e:
            print(f"Could not load game over sound: {e}")

    return sounds


# Game loop

def main():
    pygame.init()
    try:
        pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
    except Exception:
        pass

    ensure_folders()

    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption(TITLE)

    # icon
    icon = pygame.Surface((32, 32), pygame.SRCALPHA)
    pygame.draw.circle(icon, (180, 30, 30), (16, 16), 14)
    pygame.draw.circle(icon, (220, 80, 80), (16, 16), 14, 2)
    pygame.display.set_icon(icon)

    clock  = pygame.time.Clock()
    fonts  = load_fonts()
    sounds = load_sounds()
    gm     = GameManager(screen, *fonts)

    prev_state   = gm.state
    gameover_played = False

    running = True
    while running:
        dt_ms = clock.tick(FPS)

        #Events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE and gm.state == "menu":
                    running = False
                else:
                    gm.handle_event(event)
            else:
                gm.handle_event(event)

        #Update
        gm.update(dt_ms)

        #Sound triggers
        cur = gm.state

        if cur != prev_state:
            # game over → play sfx once
            if cur == "lose":
                if sounds["gameover"] and not gameover_played:
                    sounds["gameover"].play()
                    gameover_played = True

            # leaving lose/menu state → reset flag
            if prev_state == "lose" or cur == "menu":
                gameover_played = False

        prev_state = cur

        #Draw
        screen.fill((0, 0, 0))
        gm.draw()
        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()