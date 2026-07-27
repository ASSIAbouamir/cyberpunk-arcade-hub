import pygame
import random
import sys
from shared import (
    BG_COLOR, GRID_COLOR, WHITE, GRAY, DARK_GRAY, NEON_RED, NEON_GREEN, NEON_YELLOW,
    STATE_MENU, TAILLE_BLOC, draw_text, Button
)

class SnakeGame:
    def __init__(self, fenetre, clock):
        self.fenetre = fenetre
        self.clock = clock
        
    def reset(self, width, height):
        self.width = width
        self.height = height
        
        self.x = (self.width // 2) // TAILLE_BLOC * TAILLE_BLOC
        self.y = (self.height // 2) // TAILLE_BLOC * TAILLE_BLOC
        self.dx = 0
        self.dy = 0
        
        self.snake = [(self.x, self.y)]
        self.longueur = 1
        
        self.nourriture_x, self.nourriture_y = self.spawn_food()
        self.score = 0
        self.pause = False
        
        # VFX
        self.particles = []  # list of [x, y, dx, dy, color, size, lifetime, max_lifetime]
        self.popups = []     # list of [text, x, y, color, lifetime, max_lifetime]
        
        # Food pulsing
        self.food_pulse = 0
        self.food_pulse_dir = 1
        
    def spawn_food(self):
        # Spawn food aligned on block grid, within safe bounds
        cols = max(1, (self.width - TAILLE_BLOC) // TAILLE_BLOC)
        rows = max(1, (self.height - TAILLE_BLOC) // TAILLE_BLOC)
        fx = random.randrange(0, cols) * TAILLE_BLOC
        fy = random.randrange(0, rows) * TAILLE_BLOC
        return fx, fy
        
    def spawn_eat_particles(self, x, y):
        # Spawn colorful circle bursts
        for _ in range(15):
            p_dx = random.uniform(-4, 4)
            p_dy = random.uniform(-4, 4)
            color = random.choice([NEON_GREEN, NEON_YELLOW, WHITE])
            size = random.randint(3, 6)
            lifetime = random.randint(15, 30)
            self.particles.append([x + TAILLE_BLOC//2, y + TAILLE_BLOC//2, p_dx, p_dy, color, size, lifetime, lifetime])
            
    def spawn_popup(self, text, x, y):
        self.popups.append([text, x, y, NEON_GREEN, 30, 30])
        
    def update_vfx(self):
        # Update particles
        for p in self.particles[:]:
            p[0] += p[2]
            p[1] += p[3]
            p[6] -= 1
            if p[6] <= 0:
                self.particles.remove(p)
                
        # Update popups
        for pop in self.popups[:]:
            pop[2] -= 1.0  # float up
            pop[4] -= 1
            if pop[4] <= 0:
                self.popups.remove(pop)
                
    def draw_grid(self):
        for x in range(0, self.width, TAILLE_BLOC):
            pygame.draw.line(self.fenetre, GRID_COLOR, (x, 0), (x, self.height))
        for y in range(0, self.height, TAILLE_BLOC):
            pygame.draw.line(self.fenetre, GRID_COLOR, (0, y), (self.width, y))
            
    def draw_snake_segment(self, pos, is_head=False):
        x, y = pos
        radius = TAILLE_BLOC // 2
        
        # Segment body
        rect = pygame.Rect(x, y, TAILLE_BLOC, TAILLE_BLOC)
        pygame.draw.rect(self.fenetre, NEON_RED, rect, border_radius=6)
        
        # Inner detail for high-tech look
        inner_rect = pygame.Rect(x + 3, y + 3, TAILLE_BLOC - 6, TAILLE_BLOC - 6)
        pygame.draw.rect(self.fenetre, (255, 100, 130), inner_rect, border_radius=4)
        
        if is_head:
            # Draw eyes based on direction
            eye_radius = 3
            eye_color = WHITE
            pupil_color = BG_COLOR
            
            # Default to drawing looking right or current dir
            e1_pos, e2_pos = (x + 14, y + 6), (x + 14, y + 14)
            if self.dx < 0: # Left
                e1_pos, e2_pos = (x + 6, y + 6), (x + 6, y + 14)
            elif self.dy < 0: # Up
                e1_pos, e2_pos = (x + 6, y + 6), (x + 14, y + 6)
            elif self.dy > 0: # Down
                e1_pos, e2_pos = (x + 6, y + 14), (x + 14, y + 14)
                
            pygame.draw.circle(self.fenetre, eye_color, e1_pos, eye_radius)
            pygame.draw.circle(self.fenetre, eye_color, e2_pos, eye_radius)
            pygame.draw.circle(self.fenetre, pupil_color, e1_pos, 1)
            pygame.draw.circle(self.fenetre, pupil_color, e2_pos, 1)

    def draw(self):
        self.fenetre.fill(BG_COLOR)
        self.draw_grid()
        
        # Pulse food
        self.food_pulse += self.food_pulse_dir * 0.4
        if self.food_pulse >= 5 or self.food_pulse <= -2:
            self.food_pulse_dir *= -1
            
        # Draw glowing food
        food_size = TAILLE_BLOC + int(self.food_pulse)
        food_rect = pygame.Rect(
            self.nourriture_x + (TAILLE_BLOC - food_size)//2,
            self.nourriture_y + (TAILLE_BLOC - food_size)//2,
            food_size, food_size
        )
        # Glow outer rect
        glow_surf = pygame.Surface((food_size + 8, food_size + 8), pygame.SRCALPHA)
        pygame.draw.rect(glow_surf, (57, 255, 20, 60), (0, 0, food_size + 8, food_size + 8), border_radius=6)
        self.fenetre.blit(glow_surf, (food_rect.x - 4, food_rect.y - 4))
        
        pygame.draw.rect(self.fenetre, NEON_GREEN, food_rect, border_radius=6)
        pygame.draw.rect(self.fenetre, WHITE, food_rect.inflate(-6, -6), border_radius=4)
        
        # Draw Snake
        for idx, segment in enumerate(self.snake):
            is_head = (idx == len(self.snake) - 1)
            self.draw_snake_segment(segment, is_head=is_head)
            
        # Draw VFX particles
        for p in self.particles:
            alpha = int(255 * (p[6] / p[7]))
            p_color = p[4]
            # Draw particle with alpha
            p_surf = pygame.Surface((p[5]*2, p[5]*2), pygame.SRCALPHA)
            pygame.draw.circle(p_surf, (*p_color, alpha), (p[5], p[5]), p[5])
            self.fenetre.blit(p_surf, (int(p[0] - p[5]), int(p[1] - p[5])))
            
        # Draw Floating Score Popups
        for pop in self.popups:
            alpha = int(255 * (pop[4] / pop[5]))
            p_color = (*pop[3], alpha)
            # Create a font with transparency is hard in pygame directly, but we can blit it
            font_popup = pygame.font.SysFont("consolas", 20, bold=True)
            text_surf = font_popup.render(pop[0], True, pop[3])
            # Fade surface
            alpha_surf = pygame.Surface(text_surf.get_size(), pygame.SRCALPHA)
            alpha_surf.fill((255, 255, 255, alpha))
            text_surf.blit(alpha_surf, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
            self.fenetre.blit(text_surf, (pop[1], pop[2]))

        # HUD Text
        font_score = pygame.font.SysFont("consolas", 28, bold=True)
        draw_text(self.fenetre, f"Score: {self.score}", font_score, WHITE, (20, 20), glow=True)
        
        niveau = self.score // 50 + 1
        draw_text(self.fenetre, f"Niveau: {niveau}", font_score, NEON_YELLOW, (self.width - 160, 20), glow=True)
        
    def run(self):
        self.reset(self.fenetre.get_width(), self.fenetre.get_height())
        
        game_over = False
        game_close = False
        
        while not game_over:
            # Handle Game Over screen
            while game_close:
                self.fenetre.fill(BG_COLOR)
                font_title = pygame.font.SysFont("consolas", 60, bold=True)
                font_sub = pygame.font.SysFont("consolas", 24, bold=True)
                
                draw_text(self.fenetre, "GAME OVER", font_title, NEON_RED, (self.width//2, self.height//2 - 80), center=True)
                draw_text(self.fenetre, f"Score Final: {self.score}", font_sub, WHITE, (self.width//2, self.height//2 - 10), center=True)
                
                # Buttons
                btn_replay = Button("REJOUER (C)", self.width//2 - 160, self.height//2 + 50, 140, 45, NEON_GREEN, WHITE, "replay")
                btn_menu = Button("MENU (ESC)", self.width//2 + 20, self.height//2 + 50, 140, 45, GRAY, WHITE, "menu")
                
                mouse_pos = pygame.mouse.get_pos()
                btn_replay.update(mouse_pos)
                btn_menu.update(mouse_pos)
                
                btn_replay.draw(self.fenetre, font_sub)
                btn_menu.draw(self.fenetre, font_sub)
                
                pygame.display.flip()
                
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        pygame.quit()
                        sys.exit()
                    elif event.type == pygame.VIDEORESIZE:
                        self.width, self.height = event.w, event.h
                        self.fenetre = pygame.display.set_mode((self.width, self.height), pygame.RESIZABLE)
                    elif event.type == pygame.MOUSEBUTTONDOWN:
                        if btn_replay.check_click(mouse_pos):
                            self.reset(self.width, self.height)
                            game_close = False
                        elif btn_menu.check_click(mouse_pos):
                            return STATE_MENU
                    elif event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_q or event.key == pygame.K_ESCAPE:
                            return STATE_MENU
                        elif event.key == pygame.K_c:
                            self.reset(self.width, self.height)
                            game_close = False
            
            # Normal Loop Event Handling
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.VIDEORESIZE:
                    self.width, self.height = event.w, event.h
                    self.fenetre = pygame.display.set_mode((self.width, self.height), pygame.RESIZABLE)
                    # Relocate elements safely if out of screen
                    self.nourriture_x = min(self.nourriture_x, (self.width - TAILLE_BLOC) // TAILLE_BLOC * TAILLE_BLOC)
                    self.nourriture_y = min(self.nourriture_y, (self.height - TAILLE_BLOC) // TAILLE_BLOC * TAILLE_BLOC)
                    self.snake = [(min(px, (self.width - TAILLE_BLOC) // TAILLE_BLOC * TAILLE_BLOC),
                                   min(py, (self.height - TAILLE_BLOC) // TAILLE_BLOC * TAILLE_BLOC))
                                  for px, py in self.snake]
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return STATE_MENU
                    elif event.key == pygame.K_p:
                        self.pause = not self.pause
                        
                    if not self.pause:
                        # Arrow keys or ZQSD/WASD
                        if (event.key in (pygame.K_LEFT, pygame.K_a, pygame.K_q)) and self.dx == 0:
                            self.dx = -TAILLE_BLOC
                            self.dy = 0
                        elif (event.key in (pygame.K_RIGHT, pygame.K_d)) and self.dx == 0:
                            self.dx = TAILLE_BLOC
                            self.dy = 0
                        elif (event.key in (pygame.K_UP, pygame.K_w, pygame.K_z)) and self.dy == 0:
                            self.dy = -TAILLE_BLOC
                            self.dx = 0
                        elif (event.key in (pygame.K_DOWN, pygame.K_s)) and self.dy == 0:
                            self.dy = TAILLE_BLOC
                            self.dx = 0
                            
            if self.pause:
                # Darken screen slightly and show pause message
                pause_overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
                pause_overlay.fill((10, 10, 15, 150))
                self.fenetre.blit(pause_overlay, (0, 0))
                
                font_title = pygame.font.SysFont("consolas", 54, bold=True)
                font_sub = pygame.font.SysFont("consolas", 24, bold=True)
                draw_text(self.fenetre, "PAUSE", font_title, WHITE, (self.width//2, self.height//2 - 30), center=True)
                draw_text(self.fenetre, "Appuyez sur P pour reprendre", font_sub, GRAY, (self.width//2, self.height//2 + 30), center=True)
                pygame.display.update()
                self.clock.tick(10)
                continue
                
            # Update Position
            self.x += self.dx
            self.y += self.dy
            
            # Wall Collision
            if self.x < 0 or self.x >= self.width or self.y < 0 or self.y >= self.height:
                game_close = True
                
            self.snake.append((self.x, self.y))
            if len(self.snake) > self.longueur:
                del self.snake[0]
                
            # Self Collision
            if len(self.snake) != len(set(self.snake)):
                game_close = True
                
            # Food Collision
            if self.x == self.nourriture_x and self.y == self.nourriture_y:
                self.spawn_eat_particles(self.nourriture_x, self.nourriture_y)
                self.spawn_popup("+10", self.nourriture_x, self.nourriture_y)
                self.nourriture_x, self.nourriture_y = self.spawn_food()
                self.longueur += 1
                self.score += 10
                
            # Update VFX
            self.update_vfx()
            
            # Render frame
            self.draw()
            pygame.display.update()
            
            # Dynamic speed
            niveau = self.score // 50 + 1
            vitesse = 10 + (niveau - 1) * 2
            self.clock.tick(vitesse)
