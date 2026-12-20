"""Pygame-backed game window and drawing API for Steven X."""
from __future__ import annotations

class GameWindow:
    def __init__(self, pygame, width, height, title="Steven X Game", background=(24, 28, 38), fps=60):
        self.pg = pygame
        self.width, self.height = int(width), int(height)
        if self.width <= 0 or self.height <= 0:
            raise ValueError("Window dimensions must be positive")
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption(str(title))
        self.background = _color(background)
        self.clock = pygame.time.Clock()
        self.fps = max(1, int(fps))
        self.running = True
        self._keys = pygame.key.get_pressed()
        self._mouse = (0, 0)
        self._font_cache = {}
        self._last_delta = 0.0
        self.CLEAR()

    def _events(self):
        for event in self.pg.event.get():
            if event.type == self.pg.QUIT:
                self.running = False
        self._keys = self.pg.key.get_pressed()
        self._mouse = self.pg.mouse.get_pos()

    def RUNNING(self):
        self._events()
        return self.running

    def UPDATE(self):
        self._events()
        self.pg.display.flip()
        self._last_delta = self.clock.tick(self.fps) / 1000.0
        return self.running

    def CLEAR(self, color=None):
        self.screen.fill(_color(color) if color is not None else self.background)
        return self

    def RECT(self, x, y, width, height, color, filled=True, line_width=1):
        rect = self.pg.Rect(int(x), int(y), int(width), int(height))
        self.pg.draw.rect(self.screen, _color(color), rect, 0 if filled else max(1, int(line_width)))
        return self

    def CIRCLE(self, x, y, radius, color, filled=True, line_width=1):
        self.pg.draw.circle(self.screen, _color(color), (int(x), int(y)), max(0, int(radius)),
                            0 if filled else max(1, int(line_width)))
        return self

    def LINE(self, x1, y1, x2, y2, color, width=2):
        self.pg.draw.line(self.screen, _color(color), (int(x1), int(y1)), (int(x2), int(y2)), max(1, int(width)))
        return self

    def TEXT(self, x, y, content, size=24, color=(245, 245, 245)):
        size = max(1, int(size))
        if size not in self._font_cache:
            self._font_cache[size] = self.pg.font.Font(None, size)
        surface = self._font_cache[size].render(str(content), True, _color(color))
        self.screen.blit(surface, (int(x), int(y)))
        return self

    def KEY_DOWN(self, key):
        name = str(key).lower()
        try:
            code = self.pg.key.key_code(name)
            return bool(self._keys[code])
        except (ValueError, IndexError, TypeError):
            return False

    def MOUSE_X(self): return int(self._mouse[0])
    def MOUSE_Y(self): return int(self._mouse[1])
    def MOUSE_DOWN(self, button=1):
        button = int(button)
        if button not in (1, 2, 3): raise ValueError("Mouse button must be 1, 2, or 3")
        return bool(self.pg.mouse.get_pressed(3)[button-1])
    def LOAD_IMAGE(self, filename):
        return self.pg.image.load(str(filename)).convert_alpha()
    def IMAGE(self, image, x, y, width=None, height=None):
        if width is not None and height is not None:
            image = self.pg.transform.smoothscale(image, (max(1, int(width)), max(1, int(height))))
        self.screen.blit(image, (int(x), int(y)))
        return self
    def LOAD_SOUND(self, filename):
        if not self.pg.mixer.get_init(): self.pg.mixer.init()
        return self.pg.mixer.Sound(str(filename))
    def PLAY_SOUND(self, sound, loops=0):
        sound.play(loops=int(loops)); return sound
    def STOP_SOUND(self, sound):
        sound.stop(); return None
    def COLLIDE_RECT(self, x, y, width, height, other_x, other_y, other_width, other_height):
        first = self.pg.Rect(int(x), int(y), int(width), int(height))
        second = self.pg.Rect(int(other_x), int(other_y), int(other_width), int(other_height))
        return first.colliderect(second)
    def DELTA_TIME(self): return self._last_delta
    def CLOSE(self):
        if self.running:
            self.running = False
            self.pg.display.quit()
        return None

def _color(value):
    if isinstance(value, (tuple, list)) and len(value) in (3, 4):
        vals = tuple(max(0, min(255, int(v))) for v in value)
        return vals
    text = str(value).strip()
    if text.startswith('#') and len(text) in (4, 7):
        if len(text) == 4:
            text = '#' + ''.join(ch * 2 for ch in text[1:])
        return tuple(int(text[i:i+2], 16) for i in (1, 3, 5))
    names = {"BLACK": (0,0,0), "WHITE": (255,255,255), "RED": (235,70,70),
             "GREEN": (70,200,120), "BLUE": (80,130,240), "YELLOW": (245,210,75)}
    if text.upper() in names: return names[text.upper()]
    raise ValueError(f"Unsupported colour {value!r}; use a hex colour such as '#336699' or RGB list")

def new(width, height, title="Steven X Game", background="#181c26", fps=60):
    try:
        import pygame
    except ImportError as exc:
        raise ImportError("The GAME library needs Pygame. Install it with: python -m pip install pygame") from exc
    pygame.init()
    pygame.font.init()
    try:
        return GameWindow(pygame, width, height, title, background, fps)
    except Exception:
        pygame.quit()
        raise

EXPORTS = {"NEW": new, "VERSION": "1.0.0"}
