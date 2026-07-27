import pygame
import sys
import random
from shared import (
    BG_COLOR, GRID_COLOR, WHITE, GRAY, DARK_GRAY, NEON_CYAN, NEON_MAGENTA, NEON_RED, NEON_YELLOW, NEON_GREEN,
    STATE_MENU, STATE_SNAKE, STATE_PONG, STATE_BREAKOUT, draw_text, Button
)
from snake_game import SnakeGame
from pong_game import PongGame
from breakout_game import BreakoutGame

# Init pygame
pygame.init()

# Initial screen size
LARGEUR, HAUTEUR = 1000, 800
fenetre = pygame.display.set_mode((LARGEUR, HAUTEUR), pygame.RESIZABLE)
pygame.display.set_caption("Retro Arcade Hub")

clock = pygame.time.Clock()

class GameCard:
    """A premium game selection card with neon drawing previews and custom glow on hover."""
    def __init__(self, title, description, state, color, index):
        self.title = title
        self.description = description
        self.state = state
        self.color = color
        self.index = index
        self.rect = pygame.Rect(0, 0, 0, 0)
        self.is_hovered = False
        self.pulse = 0
        self.pulse_dir = 1
        
    def update_layout(self, screen_w, screen_h):
        # Grid placement: 3 cards side by side
        card_w = 260
        card_h = 360
        spacing = 40
        total_w = 3 * card_w + 2 * spacing
        start_x = (screen_w - total_w) // 2
        start_y = (screen_h - card_h) // 2 + 50
        
        self.rect = pygame.Rect(start_x + self.index * (card_w + spacing), start_y, card_w, card_h)

    def update(self, mouse_pos):
        self.is_hovered = self.rect.collidepoint(mouse_pos)
        if self.is_hovered:
            self.pulse += self.pulse_dir * 0.25
            if self.pulse >= 6 or self.pulse <= 0:
                self.pulse_dir *= -1
        else:
            self.pulse = 0

    def draw(self, surface):
        # Base container
        pygame.draw.rect(surface, DARK_GRAY, self.rect, border_radius=12)
        
        # Border with hover glow
        border_thickness = 3 if self.is_hovered else 1
        border_color = self.color if self.is_hovered else GRAY
        
        if self.is_hovered:
            # Draw outer glow
            glow_rect = self.rect.inflate(self.pulse * 2, self.pulse * 2)
            pygame.draw.rect(surface, self.color, glow_rect, width=1, border_radius=12)
            
        pygame.draw.rect(surface, border_color, self.rect, width=border_thickness, border_radius=12)
        
        # Draw game previews inside the cards
        preview_rect = pygame.Rect(self.rect.x + 20, self.rect.y + 20, self.rect.width - 40, 160)
        pygame.draw.rect(surface, BG_COLOR, preview_rect, border_radius=8)
        
        # Draw preview graphics based on the game
        if self.state == STATE_SNAKE:
            # Small snake preview
            pygame.draw.rect(surface, NEON_RED, (preview_rect.x + 30, preview_rect.y + 60, 40, 20), border_radius=4)
            pygame.draw.rect(surface, NEON_RED, (preview_rect.x + 70, preview_rect.y + 60, 20, 60), border_radius=4)
            pygame.draw.circle(surface, WHITE, (preview_rect.x + 80, preview_rect.y + 110), 3)
            # Food
            pygame.draw.rect(surface, NEON_GREEN, (preview_rect.x + 130, preview_rect.y + 105, 12, 12), border_radius=3)
        elif self.state == STATE_PONG:
            # Pong preview
            pygame.draw.rect(surface, NEON_CYAN, (preview_rect.x + 20, preview_rect.y + 45, 10, 60), border_radius=3)
            pygame.draw.rect(surface, NEON_MAGENTA, (preview_rect.x + preview_rect.width - 30, preview_rect.y + 65, 10, 60), border_radius=3)
            pygame.draw.circle(surface, WHITE, (preview_rect.x + preview_rect.width // 2 - 10, preview_rect.y + 75), 6)
            # dashed separator
            for dy in range(preview_rect.y + 15, preview_rect.y + preview_rect.height - 15, 15):
                pygame.draw.line(surface, GRAY, (preview_rect.centerx, dy), (preview_rect.centerx, dy + 8), 2)
        elif self.state == STATE_BREAKOUT:
            # Breakout preview
            for row in range(3):
                row_color = [NEON_RED, NEON_MAGENTA, NEON_CYAN][row]
                for col in range(5):
                    bw = 34
                    bh = 12
                    pygame.draw.rect(
                        surface, row_color,
                        (preview_rect.x + 12 + col * 38, preview_rect.y + 15 + row * 16, bw, bh),
                        border_radius=2
                    )
            # Paddle & ball
            pygame.draw.rect(surface, NEON_CYAN, (preview_rect.centerx - 25, preview_rect.bottom - 20, 50, 8), border_radius=3)
            pygame.draw.circle(surface, WHITE, (preview_rect.centerx - 5, preview_rect.bottom - 32), 5)
            
        # Draw texts
        font_title = pygame.font.SysFont("consolas", 24, bold=True)
        font_desc = pygame.font.SysFont("consolas", 16)
        
        draw_text(surface, self.title, font_title, WHITE, (self.rect.centerx, self.rect.y + 205), center=True, glow=self.is_hovered)
        
        # Render description wrapped or multi-line
        desc_lines = self.description.split("\n")
        for i, line in enumerate(desc_lines):
            draw_text(surface, line, font_desc, GRAY, (self.rect.centerx, self.rect.y + 245 + i * 22), center=True, glow=False)
            
        # Draw dynamic Action label at the bottom
        font_action = pygame.font.SysFont("consolas", 18, bold=True)
        action_text = "JOUER >" if self.is_hovered else "SELECT"
        action_color = self.color if self.is_hovered else GRAY
        draw_text(surface, action_text, font_action, action_color, (self.rect.centerx, self.rect.bottom - 30), center=True, glow=self.is_hovered)


def draw_menu_background(surface, screen_w, screen_h):
    """Draws a animated-looking cyber grid background."""
    surface.fill(BG_COLOR)
    grid_size = 40
    for x in range(0, screen_w, grid_size):
        pygame.draw.line(surface, GRID_COLOR, (x, 0), (x, screen_h))
    for y in range(0, screen_h, grid_size):
        pygame.draw.line(surface, GRID_COLOR, (0, y), (screen_w, y))


def menu():
    global fenetre, LARGEUR, HAUTEUR
    
    # Initialize Game Selection Cards
    cards = [
        GameCard("SNAKE STYLÉ", "Evitez les murs.\nMangez les pommes.\nNiveaux progressifs.", STATE_SNAKE, NEON_RED, 0),
        GameCard("PONG NÉON", "Affrontez l'IA.\nJeu ultra-fluide.\nPremier à 5 points.", STATE_PONG, NEON_CYAN, 1),
        GameCard("BREAKOUT CYBER", "Cassez les briques.\nPhysique réaliste.\n3 Vies dispos.", STATE_BREAKOUT, NEON_MAGENTA, 2)
    ]
    
    current_state = STATE_MENU
    
    # Game engine instances
    snake_engine = SnakeGame(fenetre, clock)
    pong_engine = PongGame(fenetre, clock)
    breakout_engine = BreakoutGame(fenetre, clock)
    
    running = True
    while running:
        if current_state == STATE_MENU:
            # Menu event loop
            mouse_pos = pygame.mouse.get_pos()
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.VIDEORESIZE:
                    LARGEUR, HAUTEUR = event.w, event.h
                    fenetre = pygame.display.set_mode((LARGEUR, HAUTEUR), pygame.RESIZABLE)
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    for card in cards:
                        if card.rect.collidepoint(mouse_pos):
                            current_state = card.state
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE or event.key == pygame.K_q:
                        running = False
                        
            # Render Menu
            draw_menu_background(fenetre, LARGEUR, HAUTEUR)
            
            # Title
            font_title = pygame.font.SysFont("consolas", 54, bold=True)
            font_subtitle = pygame.font.SysFont("consolas", 20)
            draw_text(fenetre, "RETRO ARCADE HUB", font_title, WHITE, (LARGEUR // 2, 80), center=True)
            draw_text(fenetre, "Sélectionnez un jeu pour commencer", font_subtitle, GRAY, (LARGEUR // 2, 135), center=True)
            
            # Draw Cards
            for card in cards:
                card.update_layout(LARGEUR, HAUTEUR)
                card.update(mouse_pos)
                card.draw(fenetre)
                
            # Footer instructions
            font_footer = pygame.font.SysFont("consolas", 14)
            draw_text(fenetre, "Utilisez la souris pour naviguer  •  Quitter avec ESC", font_footer, DARK_GRAY, (LARGEUR // 2, HAUTEUR - 40), center=True)
            
            pygame.display.flip()
            clock.tick(60)
            
        elif current_state == STATE_SNAKE:
            current_state = snake_engine.run()
        elif current_state == STATE_PONG:
            current_state = pong_engine.run()
        elif current_state == STATE_BREAKOUT:
            current_state = breakout_engine.run()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    menu()
