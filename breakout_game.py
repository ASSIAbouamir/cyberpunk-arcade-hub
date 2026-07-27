import pygame
import random
import sys
import math
from shared import (
    BG_COLOR, WHITE, GRAY, NEON_CYAN, NEON_MAGENTA, NEON_RED, NEON_GREEN, NEON_YELLOW, NEON_PURPLE,
    STATE_MENU, draw_text, Button
)

class BreakoutGame:
    def __init__(self, fenetre, clock):
        self.fenetre = fenetre
        self.clock = clock
        
    def reset(self, width, height):
        self.width = width
        self.height = height
        
        # Game stats
        self.score = 0
        self.lives = 3
        self.level = 1
        
        # Dimensions
        self.pad_w = 120
        self.pad_h = 15
        self.ball_r = 7
        
        # Positions
        self.px = (self.width - self.pad_w) // 2
        self.py = self.height - 50
        
        # States
        self.ball_attached = True
        self.pause = False
        
        # Ball Physics
        self.base_speed = 5.0
        self.ball_speed = self.base_speed
        self.launch_ball()
        
        # Brick Layout
        self.cols = 10
        self.rows = 5
        self.setup_bricks()
        
        # VFX
        self.trail = []        # list of [x, y, radius, color, alpha]
        self.particles = []    # list of [x, y, dx, dy, color, size, lifetime]
        self.shake = 0
        
    def launch_ball(self):
        self.bx = self.px + self.pad_w // 2
        self.by = self.py - self.ball_r
        # Launch diagonally upwards
        self.bdx = self.ball_speed * 0.707 # cos(45 deg)
        self.bdy = -self.ball_speed * 0.707 # sin(45 deg)
        self.ball_attached = True
        
    def setup_bricks(self):
        self.bricks = []
        brick_padding = 4
        top_offset = 80
        brick_h = 24
        
        # Available width for bricks
        avail_w = self.width - 20
        brick_w = (avail_w - (self.cols - 1) * brick_padding) // self.cols
        
        colors = [NEON_RED, NEON_MAGENTA, NEON_PURPLE, NEON_CYAN, NEON_GREEN]
        
        for r in range(self.rows):
            row_color = colors[r % len(colors)]
            for c in range(self.cols):
                bx = 10 + c * (brick_w + brick_padding)
                by = top_offset + r * (brick_h + brick_padding)
                rect = pygame.Rect(bx, by, brick_w, brick_h)
                self.bricks.append({
                    'rect': rect,
                    'color': row_color,
                    'active': True
                })
                
    def spawn_break_particles(self, x, y, color):
        for _ in range(12):
            dx = random.uniform(-5, 5)
            dy = random.uniform(-5, 5)
            size = random.randint(2, 5)
            lifetime = random.randint(15, 25)
            self.particles.append([x, y, dx, dy, color, size, lifetime])
            
    def update_vfx(self):
        # Trail behind ball
        if not self.ball_attached:
            self.trail.append([self.bx, self.by, self.ball_r, NEON_CYAN, 200])
            if len(self.trail) > 10:
                self.trail.pop(0)
        else:
            self.trail.clear()
            
        for t in self.trail:
            t[4] = max(0, t[4] - 25)
            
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
        self.fenetre.fill(BG_COLOR)
        
        # Draw bricks
        for brick in self.bricks:
            if brick['active']:
                r = brick['rect']
                # Draw neon brick border
                pygame.draw.rect(
                    self.fenetre, brick['color'],
                    (r.x + offset_x, r.y + offset_y, r.width, r.height),
                    border_radius=4
                )
                # Drawing details inside brick
                pygame.draw.rect(
                    self.fenetre, WHITE,
                    (r.x + 3 + offset_x, r.y + 3 + offset_y, r.width - 6, r.height - 6),
                    width=1,
                    border_radius=2
                )
                
        # Draw Paddle (Cyan glow)
        pygame.draw.rect(
            self.fenetre, NEON_CYAN,
            (int(self.px + offset_x), int(self.py + offset_y), self.pad_w, self.pad_h),
            border_radius=6
        )
        pg_surf = pygame.Surface((self.pad_w + 12, self.pad_h + 12), pygame.SRCALPHA)
        pygame.draw.rect(pg_surf, (*NEON_CYAN, 40), (0, 0, self.pad_w + 12, self.pad_h + 12), border_radius=8)
        self.fenetre.blit(pg_surf, (int(self.px - 6 + offset_x), int(self.py - 6 + offset_y)))
        
        # Draw Ball Trail
        for t in self.trail:
            if t[4] > 0:
                t_surf = pygame.Surface((t[2]*2, t[2]*2), pygame.SRCALPHA)
                pygame.draw.circle(t_surf, (*t[3], t[4]), (t[2], t[2]), t[2])
                self.fenetre.blit(t_surf, (int(t[0] - t[2] + offset_x), int(t[1] - t[2] + offset_y)))
                
        # Draw Ball
        pygame.draw.circle(self.fenetre, WHITE, (int(self.bx + offset_x), int(self.by + offset_y)), self.ball_r)
        
        # Draw Particles
        for p in self.particles:
            p_surf = pygame.Surface((p[5]*2, p[5]*2), pygame.SRCALPHA)
            pygame.draw.circle(p_surf, (*p[4], 200), (p[5], p[5]), p[5])
            self.fenetre.blit(p_surf, (int(p[0] - p[5] + offset_x), int(p[1] - p[5] + offset_y)))
            
        # Draw HUD info
        font_hud = pygame.font.SysFont("consolas", 24, bold=True)
        draw_text(self.fenetre, f"Score: {self.score}", font_hud, WHITE, (20, 20), glow=True)
        draw_text(self.fenetre, f"Vies: {self.lives}", font_hud, NEON_RED, (self.width//2, 20), center=True, glow=True)
        draw_text(self.fenetre, f"Niveau: {self.level}", font_hud, NEON_YELLOW, (self.width - 150, 20), glow=True)
        
        if self.ball_attached:
            draw_text(self.fenetre, "CLIQUEZ ou ESPACE pour lancer", pygame.font.SysFont("consolas", 20, bold=True), GRAY, (self.width//2, self.height//2 + 50), center=True)

    def run(self):
        self.reset(self.fenetre.get_width(), self.fenetre.get_height())
        
        game_over = False
        game_close = False
        winner = False
        
        while not game_over:
            # Game close loop
            while game_close:
                self.fenetre.fill(BG_COLOR)
                font_title = pygame.font.SysFont("consolas", 60, bold=True)
                font_sub = pygame.font.SysFont("consolas", 24, bold=True)
                
                title_text = "NIVEAU REUSSI !" if winner else "GAME OVER"
                title_color = NEON_GREEN if winner else NEON_RED
                
                draw_text(self.fenetre, title_text, font_title, title_color, (self.width//2, self.height//2 - 80), center=True)
                draw_text(self.fenetre, f"Score Final: {self.score}", font_sub, WHITE, (self.width//2, self.height//2 - 10), center=True)
                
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
                            
            # Normal loop inputs
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.VIDEORESIZE:
                    self.width, self.height = event.w, event.h
                    self.fenetre = pygame.display.set_mode((self.width, self.height), pygame.RESIZABLE)
                    self.py = self.height - 50
                    self.setup_bricks()
                    self.launch_ball()
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return STATE_MENU
                    elif event.key == pygame.K_p:
                        self.pause = not self.pause
                    elif event.key == pygame.K_SPACE and self.ball_attached:
                        self.ball_attached = False
                elif event.type == pygame.MOUSEBUTTONDOWN and self.ball_attached:
                    self.ball_attached = False
                    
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
                
            # Paddle movement: Keyboard and Mouse
            keys = pygame.key.get_pressed()
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                self.px = max(10, self.px - 9)
            elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                self.px = min(self.width - 10 - self.pad_w, self.px + 9)
            else:
                # Mouse position
                mx = pygame.mouse.get_pos()[0]
                self.px = max(10, min(self.width - 10 - self.pad_w, mx - self.pad_w//2))
                
            # Ball Update
            if self.ball_attached:
                self.bx = self.px + self.pad_w // 2
                self.by = self.py - self.ball_r
            else:
                self.bx += self.bdx
                self.by += self.bdy
                
                # Boundary physics (Left/Right)
                if self.bx - self.ball_r <= 0:
                    self.bx = self.ball_r
                    self.bdx = -self.bdx
                    self.shake = 4
                elif self.bx + self.ball_r >= self.width:
                    self.bx = self.width - self.ball_r
                    self.bdx = -self.bdx
                    self.shake = 4
                    
                # Wall physics (Top)
                if self.by - self.ball_r <= 50: # Safe zone below score
                    self.by = 50 + self.ball_r
                    self.bdy = -self.bdy
                    self.shake = 4
                    
                # Out of bounds (Bottom)
                if self.by + self.ball_r >= self.height:
                    self.lives -= 1
                    if self.lives <= 0:
                        game_close = True
                        winner = False
                    else:
                        self.launch_ball()
                        
                # Paddle bounce physics
                if self.bdy > 0: # Ball coming down
                    if (self.by + self.ball_r >= self.py) and (self.by - self.ball_r <= self.py + self.pad_h):
                        if (self.bx >= self.px) and (self.bx <= self.px + self.pad_w):
                            # Direction based on where ball hits the paddle
                            offset = (self.bx - (self.px + self.pad_w // 2)) / (self.pad_w // 2)
                            angle = offset * (math.pi/3) # max 60 deg bounce angle
                            
                            self.bdx = self.ball_speed * math.sin(angle)
                            self.bdy = -self.ball_speed * math.cos(angle)
                            
                            self.by = self.py - self.ball_r
                            self.shake = 6
                            self.spawn_break_particles(self.bx, self.by, NEON_CYAN)
                            
                # Brick collisions
                ball_rect = pygame.Rect(self.bx - self.ball_r, self.by - self.ball_r, self.ball_r * 2, self.ball_r * 2)
                for brick in self.bricks:
                    if brick['active'] and ball_rect.colliderect(brick['rect']):
                        # Collision occurred! Find out which side
                        r = brick['rect']
                        brick['active'] = False
                        self.score += 20
                        self.shake = 8
                        self.spawn_break_particles(r.centerx, r.centery, brick['color'])
                        
                        # Dynamic bounce physics based on overlap
                        overlap_left = ball_rect.right - r.left
                        overlap_right = r.right - ball_rect.left
                        overlap_top = ball_rect.bottom - r.top
                        overlap_bottom = r.bottom - ball_rect.top
                        
                        min_x = min(overlap_left, overlap_right)
                        min_y = min(overlap_top, overlap_bottom)
                        
                        if min_x < min_y:
                            # Bounce horizontally
                            self.bdx = -self.bdx
                        else:
                            # Bounce vertically
                            self.bdy = -self.bdy
                            
                        # Speed up slightly over time
                        self.ball_speed = min(9.5, self.ball_speed + 0.1)
                        break # Only process one brick hit per frame
                        
                # Level check
                if all(not b['active'] for b in self.bricks):
                    self.level += 1
                    self.ball_speed = self.base_speed + (self.level - 1) * 0.5
                    self.setup_bricks()
                    self.launch_ball()
                    
            # VFX updates
            self.update_vfx()
            
            # Apply screen shake offsets
            ox = random.uniform(-self.shake, self.shake) if self.shake > 0 else 0
            oy = random.uniform(-self.shake, self.shake) if self.shake > 0 else 0
            
            self.draw(ox, oy)
            pygame.display.update()
            
            self.clock.tick(60) # 60 FPS for smooth brick breaker physics
