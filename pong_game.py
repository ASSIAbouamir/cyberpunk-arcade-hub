import pygame
import random
import sys
import math
from shared import (
    BG_COLOR, WHITE, GRAY, NEON_CYAN, NEON_MAGENTA, NEON_RED, NEON_YELLOW,
    STATE_MENU, draw_text, Button
)

class PongGame:
    def __init__(self, fenetre, clock):
        self.fenetre = fenetre
        self.clock = clock
        
    def reset(self, width, height):
        self.width = width
        self.height = height
        
        # Dimensions
        self.pad_w = 15
        self.pad_h = 90
        self.ball_r = 8
        
        # Positions
        self.py = (self.height - self.pad_h) // 2
        self.ay = (self.height - self.pad_h) // 2
        
        self.bx = self.width // 2
        self.by = self.height // 2
        
        # Physics
        self.base_speed = 7
        self.ball_speed = self.base_speed
        self.launch_ball()
        
        # Scores
        self.player_score = 0
        self.ai_score = 0
        self.winning_score = 5
        
        # AI configuration
        self.ai_max_speed = 5.5
        
        # VFX
        self.trail = []        # list of [x, y, radius, color, alpha]
        self.particles = []    # list of [x, y, dx, dy, color, size, lifetime]
        self.shake = 0
        self.pause = False
        
    def launch_ball(self):
        angle = random.uniform(-math.pi/4, math.pi/4)
        direction = -1 if random.random() < 0.5 else 1
        self.bdx = direction * self.ball_speed * math.cos(angle)
        self.bdy = self.ball_speed * math.sin(angle)
        self.bx = self.width // 2
        self.by = self.height // 2
        
    def spawn_hit_particles(self, x, y, color):
        for _ in range(10):
            dx = random.uniform(-4, 4)
            dy = random.uniform(-4, 4)
            size = random.randint(2, 5)
            lifetime = random.randint(10, 20)
            self.particles.append([x, y, dx, dy, color, size, lifetime])
            
    def update_vfx(self):
        # Trail behind ball
        self.trail.append([self.bx, self.by, self.ball_r, NEON_YELLOW, 255])
        if len(self.trail) > 15:
            self.trail.pop(0)
            
        for t in self.trail:
            t[4] = max(0, t[4] - 17) # fade alpha
            
        # Particles
        for p in self.particles[:]:
            p[0] += p[2]
            p[1] += p[3]
            p[6] -= 1
            if p[6] <= 0:
                self.particles.remove(p)
                
        # Screenshake decay
        if self.shake > 0:
            self.shake = max(0, self.shake - 0.5)
            
    def draw(self, offset_x=0, offset_y=0):
        # Draw game with screen shake offset
        self.fenetre.fill(BG_COLOR)
        
        # Neon center dashed line
        line_w = 4
        dash_h = 15
        space_h = 10
        for y in range(0, self.height, dash_h + space_h):
            pygame.draw.rect(self.fenetre, (40, 40, 60), (self.width//2 - line_w//2 + offset_x, y + offset_y, line_w, dash_h))
            
        # Draw Ball Trail
        for t in self.trail:
            if t[4] > 0:
                t_surf = pygame.Surface((t[2]*2, t[2]*2), pygame.SRCALPHA)
                pygame.draw.circle(t_surf, (*t[3], t[4]), (t[2], t[2]), t[2])
                self.fenetre.blit(t_surf, (int(t[0] - t[2] + offset_x), int(t[1] - t[2] + offset_y)))
                
        # Draw Ball
        pygame.draw.circle(self.fenetre, WHITE, (int(self.bx + offset_x), int(self.by + offset_y)), self.ball_r)
        
        # Draw Player Paddle (Cyan)
        pygame.draw.rect(
            self.fenetre, NEON_CYAN,
            (20 + offset_x, int(self.py + offset_y), self.pad_w, self.pad_h),
            border_radius=5
        )
        # Glow player paddle
        pg_surf = pygame.Surface((self.pad_w + 10, self.pad_h + 10), pygame.SRCALPHA)
        pygame.draw.rect(pg_surf, (*NEON_CYAN, 40), (0, 0, self.pad_w + 10, self.pad_h + 10), border_radius=6)
        self.fenetre.blit(pg_surf, (15 + offset_x, int(self.py - 5 + offset_y)))
        
        # Draw AI Paddle (Magenta)
        pygame.draw.rect(
            self.fenetre, NEON_MAGENTA,
            (self.width - 20 - self.pad_w + offset_x, int(self.ay + offset_y), self.pad_w, self.pad_h),
            border_radius=5
        )
        # Glow AI paddle
        ag_surf = pygame.Surface((self.pad_w + 10, self.pad_h + 10), pygame.SRCALPHA)
        pygame.draw.rect(ag_surf, (*NEON_MAGENTA, 40), (0, 0, self.pad_w + 10, self.pad_h + 10), border_radius=6)
        self.fenetre.blit(ag_surf, (self.width - 25 - self.pad_w + offset_x, int(self.ay - 5 + offset_y)))
        
        # Draw Particles
        for p in self.particles:
            p_surf = pygame.Surface((p[5]*2, p[5]*2), pygame.SRCALPHA)
            pygame.draw.circle(p_surf, (*p[4], 200), (p[5], p[5]), p[5])
            self.fenetre.blit(p_surf, (int(p[0] - p[5] + offset_x), int(p[1] - p[5] + offset_y)))
            
        # Draw Scores
        font_score = pygame.font.SysFont("consolas", 60, bold=True)
        draw_text(self.fenetre, str(self.player_score), font_score, NEON_CYAN, (self.width//2 - 100, 30), center=True)
        draw_text(self.fenetre, str(self.ai_score), font_score, NEON_MAGENTA, (self.width//2 + 100, 30), center=True)
        
    def run(self):
        self.reset(self.fenetre.get_width(), self.fenetre.get_height())
        
        game_over = False
        game_close = False
        winner = ""
        
        while not game_over:
            # Game Over screen
            while game_close:
                self.fenetre.fill(BG_COLOR)
                font_title = pygame.font.SysFont("consolas", 60, bold=True)
                font_sub = pygame.font.SysFont("consolas", 24, bold=True)
                
                title_text = "VICTOIRE !" if winner == "player" else "DEFAITE"
                title_color = NEON_CYAN if winner == "player" else NEON_RED
                
                draw_text(self.fenetre, title_text, font_title, title_color, (self.width//2, self.height//2 - 80), center=True)
                draw_text(self.fenetre, f"Score: {self.player_score} - {self.ai_score}", font_sub, WHITE, (self.width//2, self.height//2 - 10), center=True)
                
                # Buttons
                btn_replay = Button("REJOUER (C)", self.width//2 - 160, self.height//2 + 50, 140, 45, NEON_CYAN, WHITE, "replay")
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
                        if event.key in (pygame.K_ESCAPE, pygame.K_q):
                            return STATE_MENU
                        elif event.key == pygame.K_c:
                            self.reset(self.width, self.height)
                            game_close = False
                            
            # Process inputs
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.VIDEORESIZE:
                    self.width, self.height = event.w, event.h
                    self.fenetre = pygame.display.set_mode((self.width, self.height), pygame.RESIZABLE)
                    self.bx = min(self.bx, self.width - self.ball_r)
                    self.by = min(self.by, self.height - self.ball_r)
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return STATE_MENU
                    elif event.key == pygame.K_p:
                        self.pause = not self.pause
                        
            # Handle pause
            if self.pause:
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
                
            # Controls: Mouse OR Keyboard
            keys = pygame.key.get_pressed()
            if keys[pygame.K_UP] or keys[pygame.K_w] or keys[pygame.K_z]:
                self.py = max(0, self.py - 8)
            elif keys[pygame.K_DOWN] or keys[pygame.K_s]:
                self.py = min(self.height - self.pad_h, self.py + 8)
            else:
                # Fallback to smooth mouse tracking (interactive and polished)
                my = pygame.mouse.get_pos()[1]
                self.py = max(0, min(self.height - self.pad_h, my - self.pad_h//2))
                
            # AI Logic (Smooth linear interpolation toward ball position)
            target_ay = self.by - self.pad_h//2
            diff = target_ay - self.ay
            
            # Bound movement rate to prevent impossible AI
            move_step = min(abs(diff), self.ai_max_speed)
            if diff > 0:
                self.ay = min(self.height - self.pad_h, self.ay + move_step)
            elif diff < 0:
                self.ay = max(0, self.ay - move_step)
                
            # Ball Physics
            self.bx += self.bdx
            self.by += self.bdy
            
            # Wall Collision (Top/Bottom)
            if self.by - self.ball_r <= 0:
                self.by = self.ball_r
                self.bdy = -self.bdy
                self.shake = 3
                self.spawn_hit_particles(self.bx, self.by, WHITE)
            elif self.by + self.ball_r >= self.height:
                self.by = self.height - self.ball_r
                self.bdy = -self.bdy
                self.shake = 3
                self.spawn_hit_particles(self.bx, self.by, WHITE)
                
            # Paddle Collision (Player - Left)
            if self.bx - self.ball_r <= 35: # Close to player wall
                if self.bx - self.ball_r >= 20: # Within paddle width
                    if self.by >= self.py and self.by <= self.py + self.pad_h:
                        # Angle calculated by distance from paddle center
                        offset = (self.by - (self.py + self.pad_h//2)) / (self.pad_h//2)
                        angle = offset * (math.pi/3.5) # max angle ~50 degrees
                        self.ball_speed += 0.4 # speed up on each hit
                        self.bdx = self.ball_speed * math.cos(angle)
                        self.bdy = self.ball_speed * math.sin(angle)
                        self.bx = 35 + self.ball_r
                        self.shake = 8
                        self.spawn_hit_particles(self.bx, self.by, NEON_CYAN)
                        
            # Paddle Collision (AI - Right)
            if self.bx + self.ball_r >= self.width - 35:
                if self.bx + self.ball_r <= self.width - 20:
                    if self.by >= self.ay and self.by <= self.ay + self.pad_h:
                        offset = (self.by - (self.ay + self.pad_h//2)) / (self.pad_h//2)
                        angle = offset * (math.pi/3.5)
                        self.ball_speed += 0.4
                        self.bdx = -self.ball_speed * math.cos(angle)
                        self.bdy = self.ball_speed * math.sin(angle)
                        self.bx = self.width - 35 - self.ball_r
                        self.shake = 8
                        self.spawn_hit_particles(self.bx, self.by, NEON_MAGENTA)
                        
            # Out of bounds scoring
            if self.bx < 0:
                self.ai_score += 1
                if self.ai_score >= self.winning_score:
                    game_close = True
                    winner = "ai"
                else:
                    self.ball_speed = self.base_speed
                    self.launch_ball()
            elif self.bx > self.width:
                self.player_score += 1
                if self.player_score >= self.winning_score:
                    game_close = True
                    winner = "player"
                else:
                    self.ball_speed = self.base_speed
                    self.launch_ball()
                    
            # VFX updates
            self.update_vfx()
            
            # Apply screen shake offsets
            ox = random.uniform(-self.shake, self.shake) if self.shake > 0 else 0
            oy = random.uniform(-self.shake, self.shake) if self.shake > 0 else 0
            
            self.draw(ox, oy)
            pygame.display.update()
            
            self.clock.tick(60) # Pong runs at 60 FPS for extreme smoothness
