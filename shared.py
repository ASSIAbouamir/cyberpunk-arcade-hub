import pygame

# State Constants
STATE_MENU = "menu"
STATE_SNAKE = "snake"
STATE_PONG = "pong"
STATE_BREAKOUT = "breakout"

# Color Palette (Futuristic Neon Cyberpunk Theme)
BG_COLOR = (15, 15, 22)
GRID_COLOR = (25, 25, 35)
WHITE = (245, 245, 250)
GRAY = (120, 120, 140)
DARK_GRAY = (35, 35, 45)
SHADOW_COLOR = (5, 5, 8)

# Neon Colors
NEON_CYAN = (0, 240, 255)
NEON_MAGENTA = (255, 0, 127)
NEON_RED = (255, 51, 102)
NEON_GREEN = (57, 255, 20)
NEON_YELLOW = (255, 235, 59)
NEON_PURPLE = (188, 19, 254)

# Global configuration
TAILLE_BLOC = 20

def draw_text(surface, text, font, color, pos, center=False, glow=True):
    """Draws text with optional neon glow/shadow offset."""
    x, y = pos
    if glow:
        # Subtle dark shadow/glow offset
        glow_color = (max(0, color[0]-120), max(0, color[1]-120), max(0, color[2]-120))
        for ox, oy in [(-2, -2), (2, -2), (-2, 2), (2, 2), (0, 3)]:
            shadow_surface = font.render(text, True, glow_color)
            shadow_rect = shadow_surface.get_rect()
            if center:
                shadow_rect.center = (x + ox, y + oy)
            else:
                shadow_rect.topleft = (x + ox, y + oy)
            surface.blit(shadow_surface, shadow_rect)
            
    text_surface = font.render(text, True, color)
    rect = text_surface.get_rect()
    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    surface.blit(text_surface, rect)

class Button:
    """An interactive button with modern neon aesthetics, animations, and sound triggers."""
    def __init__(self, text, x, y, width, height, color, hover_color, action_state):
        self.text = text
        self.rect = pygame.Rect(x, y, width, height)
        self.color = color
        self.hover_color = hover_color
        self.action_state = action_state
        self.is_hovered = False
        self.pulse = 0
        self.pulse_dir = 1

    def update(self, mouse_pos):
        self.is_hovered = self.rect.collidepoint(mouse_pos)
        if self.is_hovered:
            # Animation pulse
            self.pulse += self.pulse_dir * 0.2
            if self.pulse >= 4 or self.pulse <= 0:
                self.pulse_dir *= -1
        else:
            self.pulse = 0

    def draw(self, surface, font):
        # Base background
        pygame.draw.rect(surface, DARK_GRAY, self.rect, border_radius=8)
        
        # Border glow animation if hovered
        border_color = self.hover_color if self.is_hovered else self.color
        border_thickness = 3 if self.is_hovered else 1
        
        # Draw soft outer border
        if self.is_hovered:
            glow_rect = self.rect.inflate(self.pulse * 2, self.pulse * 2)
            pygame.draw.rect(surface, self.hover_color, glow_rect, width=1, border_radius=8)
            
        pygame.draw.rect(surface, border_color, self.rect, width=border_thickness, border_radius=8)
        
        # Centered Text
        text_color = WHITE if self.is_hovered else GRAY
        draw_text(surface, self.text, font, text_color, self.rect.center, center=True, glow=self.is_hovered)

    def check_click(self, mouse_pos):
        return self.rect.collidepoint(mouse_pos)
