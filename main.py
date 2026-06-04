'''
Name: Subhan, Hoshang, Dane
Period: 5
Date: April/30/2026
Teacher: Mr. Philips

Asset Credits:
- Background Image: AI Generated (Google Imagen 3 via Antigravity AI)
- Audio Assets: Standard Open Source Audio assets (background, hit, start, game_over)
- Programming: Handcrafted by Subhan, Hoshang, Dane (no AI code generation allowed)
'''

import pygame
import math
import random

pygame.init()
pygame.mixer.init()  # Initialize sound mixer

SIZE = (800, 450)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (150, 0, 0)
GREEN = (0, 150, 0)
BLUE = (0, 0, 150)
LIGHT_GRAY = (220, 220, 220)
YELLOW = (255, 255, 0)
DARK_GRAY = (50, 50, 50)

screen = pygame.display.set_mode(SIZE, pygame.SCALED)
pygame.display.set_caption("Target Tanks")
clock = pygame.time.Clock()

objects = []
frame_rate = 60
ground = SIZE[1] - 80
done = False
target_timer = 0
explosions = []  # List to store hit shockwave explosions [x, y, max_radius, current_radius, color]

# Game Session Variables
game_state = "MENU"  # MENU, CONTROLS, PLAY, OVER
time_left = 60       # 60 seconds time limit
timer_frames = 0
winner_text = ""

# ----------------- SOUND & MUSIC ASSETS -----------------
start_sound = None
hit_sound = None
game_over_sound = None
music_loaded = False

try:
    start_sound = pygame.mixer.Sound("start game.mp3")
    hit_sound = pygame.mixer.Sound("ball hit.mp3")
    game_over_sound = pygame.mixer.Sound("game over.mp3")
    pygame.mixer.music.load("background.mp3")
    music_loaded = True
except Exception as e:
    print("Sound/Music loading skipped or failed:", e)

# ----------------- BACKGROUND IMAGE ASSETS -----------------
bg_img = None
try:
    bg_img = pygame.image.load("background.png")
    bg_img = pygame.transform.scale(bg_img, SIZE)
except Exception as e:
    print("Background image loading failed, using default solid colors:", e)


# ----------------- BONUS: COMBINED CLASS -----------------
# A single unified class representing Players, Projectiles, and Targets!
class GameObject():
    def __init__(self, obj_type, number=0, x=0, y=0, color=BLUE, power=5, angle=0):
        self.obj_type = obj_type  # "PLAYER", "PROJECTILE", "TARGET"
        self.player = number
        self.x = x
        self.y = y
        self.vx = 0
        self.vy = 0
        self.color = color
        self.active = True
        
        # Player attributes
        self.angle = angle
        self.angle_change = 0
        self.power = power
        self.points = 0  
        self.health = 100  # Added health points for tanks
        
        # Projectile attributes
        if self.obj_type == "PROJECTILE":
            radian_angle = math.radians(angle)
            self.vx = power * math.cos(radian_angle)
            self.vy = -power * math.sin(radian_angle)
            self.gravity = 0.05
            
        # Target attributes
        self.radius = 15

    def move(self):
        if not self.active:
            return

        if self.obj_type == "PLAYER":
            self.x += self.vx
            # Keep player within screen bounds
            if self.x < 0:
                self.x = 0
            elif self.x > SIZE[0] - 100:
                self.x = SIZE[0] - 100

            # Adjust turret angle between 0 and 90 degrees
            if 0 <= self.angle <= 90:
                self.angle += self.angle_change
            if self.angle < 0:
                self.angle = 0
            elif self.angle > 90:
                self.angle = 90

        elif self.obj_type == "PROJECTILE":
            self.x += self.vx
            self.y += self.vy
            self.vy += self.gravity

        elif self.obj_type == "TARGET":
            self.x += self.vx
            self.y += self.vy

    def draw(self):
        if not self.active:
            return

        if self.obj_type == "PLAYER":
            # Draw health bar background (Red) and foreground (Green)
            pygame.draw.rect(screen, RED, [self.x, self.y - 30, 100, 8])
            pygame.draw.rect(screen, GREEN, [self.x, self.y - 30, max(0, self.health), 8])

            # Tank body
            pygame.draw.rect(screen, self.color, [self.x, self.y, 100, 50])
            # Turret barrel
            radian_angle = math.radians(self.angle)
            x_offset = 70 * math.cos(radian_angle)
            y_offset = 70 * math.sin(radian_angle)
            
            if self.player == 1:
                pygame.draw.circle(screen, self.color, [self.x + 30, self.y], 30)
                pygame.draw.line(screen, self.color, [self.x + 30, self.y - 15], [self.x + 30 + x_offset, self.y - 15 - y_offset], 10)
            else:
                pygame.draw.circle(screen, self.color, [self.x + 70, self.y], 30)
                pygame.draw.line(screen, self.color, [self.x + 70 - x_offset, self.y - 15 - y_offset], [self.x + 70, self.y - 15], 10)

        elif self.obj_type == "PROJECTILE":
            # Draw bullet
            pygame.draw.circle(screen, BLACK, [int(self.x), int(self.y)], 5)

        elif self.obj_type == "TARGET":
            # Draw bullseye target
            pygame.draw.circle(screen, RED, [int(self.x), int(self.y)], self.radius)
            pygame.draw.circle(screen, WHITE, [int(self.x), int(self.y)], self.radius - 5)
            pygame.draw.circle(screen, RED, [int(self.x), int(self.y)], self.radius - 10)


# Initialize players using the combined GameObject class
player1 = GameObject("PLAYER", number=1, x=50, y=ground, color=BLUE)
player2 = GameObject("PLAYER", number=2, x=650, y=ground, color=RED)
objects.append(player1)
objects.append(player2)

# Set up font for displaying UI and menus (using standard system fonts to avoid crashes)
font = pygame.font.SysFont(None, 36)
font_large = pygame.font.SysFont(None, 64)
font_small = pygame.font.SysFont(None, 24)

while not done:
    ## Input Event Handling
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            done = True
            
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_TAB:
                pygame.display.toggle_fullscreen()
                
            if game_state == "MENU":
                if event.key == pygame.K_SPACE:
                    # Initialize / Reset gameplay session variables
                    game_state = "PLAY"
                    time_left = 60
                    timer_frames = 0
                    player1.points = 0
                    player1.health = 100
                    player1.x = 50
                    player1.angle = 45
                    player2.points = 0
                    player2.health = 100
                    player2.x = 650
                    player2.angle = 45
                    
                    objects = [player1, player2]
                    explosions.clear()
                    
                    if start_sound:
                        start_sound.play()
                    if music_loaded:
                        try:
                            pygame.mixer.music.play(-1)
                        except:
                            pass
                elif event.key == pygame.K_c:
                    game_state = "CONTROLS"

            elif game_state == "CONTROLS":
                if event.key == pygame.K_BACKSPACE or event.key == pygame.K_ESCAPE:
                    game_state = "MENU"

            elif game_state == "PLAY":
                # Player 1 Movement & Angle Controls
                if event.key == pygame.K_a:
                    player1.vx = -2
                elif event.key == pygame.K_d:
                    player1.vx = 2
                elif event.key == pygame.K_w:
                    player1.angle_change = 1
                elif event.key == pygame.K_s:
                    player1.angle_change = -1
                elif event.key == pygame.K_SPACE:
                    p1_projectile = GameObject("PROJECTILE", number=1, x=player1.x + 30, y=player1.y - 15, power=player1.power, angle=player1.angle)
                    objects.append(p1_projectile)
                    
                # Player 2 Movement & Angle Controls
                if event.key == pygame.K_LEFT:
                    player2.vx = -2
                elif event.key == pygame.K_RIGHT:
                    player2.vx = 2
                elif event.key == pygame.K_UP:
                    player2.angle_change = 1
                elif event.key == pygame.K_DOWN:
                    player2.angle_change = -1
                elif event.key == pygame.K_KP_ENTER:
                    p2_projectile = GameObject("PROJECTILE", number=2, x=player2.x + 70, y=player2.y - 15, power=player2.power, angle=180 - player2.angle)
                    objects.append(p2_projectile)
                    
            elif game_state == "OVER":
                if event.key == pygame.K_r:
                    game_state = "MENU"
                    try:
                        pygame.mixer.music.stop()
                    except:
                        pass
                
        elif event.type == pygame.KEYUP:
            if game_state == "PLAY":
                # Stop Player 1
                if event.key in (pygame.K_a, pygame.K_d):
                    player1.vx = 0
                elif event.key in (pygame.K_w, pygame.K_s):
                    player1.angle_change = 0
                    
                # Stop Player 2
                if event.key in (pygame.K_LEFT, pygame.K_RIGHT):
                    player2.vx = 0
                elif event.key in (pygame.K_UP, pygame.K_DOWN):
                    player2.angle_change = 0

    if game_state == "PLAY":
        ## Timer Countdown logic
        timer_frames += 1
        if timer_frames >= 60:
            timer_frames = 0
            time_left -= 1
            if time_left <= 0:
                # Trigger Game Over
                game_state = "OVER"
                pygame.mixer.music.stop()
                if game_over_sound:
                    game_over_sound.play()
                
                # Determine Winner based on scoring system points
                if player1.points > player2.points:
                    winner_text = "WINNER: PLAYER 1 (BLUE)!"
                elif player2.points > player1.points:
                    winner_text = "WINNER: PLAYER 2 (RED)!"
                else:
                    winner_text = "IT'S A DRAW!"

        ## Target Spawning (Spawns flying targets at custom interval)
        target_timer += 1
        if target_timer >= 120:  # Spawns every 2 seconds
            target_timer = 0
            # Choose side to fly from
            if random.choice([True, False]):
                tx = -30
                ty = random.randint(50, 180)
                tvx = random.uniform(1.5, 3.5)
            else:
                tx = SIZE[0] + 30
                ty = random.randint(50, 180)
                tvx = random.uniform(-3.5, -1.5)
                
            target_item = GameObject("TARGET", x=tx, y=ty)
            target_item.vx = tvx
            objects.append(target_item)

        ## Game Physics & Entity updates
        for entity in objects:
            entity.move()

        # Update active shockwave explosions
        for exp in list(explosions):
            exp[3] += 2  # Grow the explosion radius
            if exp[3] >= exp[2]:
                explosions.remove(exp)

        ## ----------------- HIT DETECTION -----------------
        projectiles = [obj for obj in objects if obj.obj_type == "PROJECTILE"]
        targets = [obj for obj in objects if obj.obj_type == "TARGET"]
        players = [obj for obj in objects if obj.obj_type == "PLAYER"]

        for proj in projectiles:
            if not proj.active:
                continue
                
            # 1. Projectiles vs Targets (Circle distance collision check)
            for target in targets:
                if not target.active:
                    continue
                dist = math.hypot(proj.x - target.x, proj.y - target.y)
                if dist < (5 + target.radius):
                    proj.active = False
                    target.active = False
                    # Trigger explosion and audio cue
                    explosions.append([target.x, target.y, 25, 2, RED])
                    if hit_sound:
                        hit_sound.play()
                    # Add 10 points to the player who fired
                    if proj.player == 1:
                        player1.points += 10
                    elif proj.player == 2:
                        player2.points += 10
                    break

            # 2. Projectiles vs Players (Tank hit rect collision check)
            for player in players:
                if not proj.active:
                    break
                # Hitbox encapsulates tank body and turret base
                player_rect = pygame.Rect(player.x, player.y - 15, 100, 65)
                if player_rect.collidepoint(proj.x, proj.y):
                    proj.active = False
                    # Trigger explosion and audio cue
                    explosions.append([proj.x, proj.y, 45, 2, YELLOW])
                    if hit_sound:
                        hit_sound.play()
                    
                    # Apply damage & points if you hit the opponent tank!
                    if proj.player != player.player:
                        player.health -= 20  # Deals 20 damage
                        if player.health <= 0:
                            player.health = 100  # Reset health
                            # Bonus points (+100) for a full KO!
                            if proj.player == 1:
                                player1.points += 100
                            elif proj.player == 2:
                                player2.points += 100
                        else:
                            # Regular hit points (+25)
                            if proj.player == 1:
                                player1.points += 25
                            elif proj.player == 2:
                                player2.points += 25

        # Clean up off-screen objects and inactive objects
        for entity in list(objects):
            if entity.obj_type == "PROJECTILE":
                # Ground limit or off-screen boundaries
                if entity.y > ground + 50 or entity.x < -50 or entity.x > SIZE[0] + 50:
                    entity.active = False
            elif entity.obj_type == "TARGET":
                # Off-screen boundaries
                if (entity.vx > 0 and entity.x > SIZE[0] + 50) or (entity.vx < 0 and entity.x < -50):
                    entity.active = False

        # Filter active game objects
        objects = [obj for obj in objects if obj.active]

    ## ----------------- DRAWING ELEMENTS -----------------
    if game_state == "MENU":
        # Draw Menu Background
        if bg_img:
            screen.blit(bg_img, (0, 0))
        else:
            screen.fill(LIGHT_GRAY)
            
        # Title
        menu_title = font_large.render("TARGET TANKS", True, BLACK)
        screen.blit(menu_title, (SIZE[0] // 2 - menu_title.get_width() // 2, 100))
        
        # Subtitle instructions
        start_instruction = font.render("Press SPACE to Start Game", True, BLUE)
        controls_instruction = font.render("Press C to View Controls", True, RED)
        screen.blit(start_instruction, (SIZE[0] // 2 - start_instruction.get_width() // 2, 220))
        screen.blit(controls_instruction, (SIZE[0] // 2 - controls_instruction.get_width() // 2, 280))
        
        # Header credits
        cred_text = font_small.render("Created by: Subhan, Hoshang, Dane (Period 5)", True, BLACK)
        screen.blit(cred_text, (SIZE[0] // 2 - cred_text.get_width() // 2, 380))

    elif game_state == "CONTROLS":
        # Draw Controls screen background
        screen.fill(LIGHT_GRAY)
        
        title_controls = font_large.render("GAME CONTROLS", True, BLACK)
        screen.blit(title_controls, (SIZE[0] // 2 - title_controls.get_width() // 2, 40))
        
        # Player 1 controls info box
        p1_title = font.render("Player 1 (BLUE TANK)", True, BLUE)
        screen.blit(p1_title, (80, 130))
        p1_ctrl1 = font_small.render("- A / D : Move Left / Right", True, BLACK)
        p1_ctrl2 = font_small.render("- W / S : Aim Barrel Up / Down", True, BLACK)
        p1_ctrl3 = font_small.render("- SPACE : Fire Projectile", True, BLACK)
        screen.blit(p1_ctrl1, (80, 180))
        screen.blit(p1_ctrl2, (80, 210))
        screen.blit(p1_ctrl3, (80, 240))
        
        # Player 2 controls info box
        p2_title = font.render("Player 2 (RED TANK)", True, RED)
        screen.blit(p2_title, (450, 130))
        p2_ctrl1 = font_small.render("- Left / Right Arrows : Move Left / Right", True, BLACK)
        p2_ctrl2 = font_small.render("- Up / Down Arrows : Aim Barrel Up / Down", True, BLACK)
        p2_ctrl3 = font_small.render("- Keypad Enter : Fire Projectile", True, BLACK)
        screen.blit(p2_ctrl1, (450, 180))
        screen.blit(p2_ctrl2, (450, 210))
        screen.blit(p2_ctrl3, (450, 240))
        
        # Scoring guide
        scoring_title = font.render("SCORING SYSTEM", True, BLACK)
        screen.blit(scoring_title, (SIZE[0] // 2 - scoring_title.get_width() // 2, 290))
        scoring_guide = font_small.render("Target Hit: +10 pts | Tank Hit: +25 pts | Tank KO (0 Health): +100 pts!", True, BLACK)
        screen.blit(scoring_guide, (SIZE[0] // 2 - scoring_guide.get_width() // 2, 330))
        
        back_text = font.render("Press BACKSPACE to return to menu", True, BLACK)
        screen.blit(back_text, (SIZE[0] // 2 - back_text.get_width() // 2, 380))

    elif game_state == "PLAY":
        # Draw Gameplay Environment
        if bg_img:
            screen.blit(bg_img, (0, 0))
        else:
            screen.fill(WHITE)
        
        # Draw green grass ground at the bottom
        pygame.draw.rect(screen, GREEN, [0, ground + 50, SIZE[0], SIZE[1] - (ground + 50)])

        # Draw all active entities
        for entity in objects:
            entity.draw()

        # Draw active hit shockwave explosions
        for exp in explosions:
            pygame.draw.circle(screen, exp[4], [int(exp[0]), int(exp[1])], int(exp[3]), 3)

        # Draw UI Score Points
        p1_score = font.render(f"P1 Points: {player1.points}", True, BLUE)
        p2_score = font.render(f"P2 Points: {player2.points}", True, RED)
        screen.blit(p1_score, (20, 20))
        screen.blit(p2_score, (SIZE[0] - 200, 20))
        
        # Draw remaining time centered
        time_text = font.render(f"Time: {time_left}s", True, BLACK)
        screen.blit(time_text, (SIZE[0] // 2 - time_text.get_width() // 2, 20))

    elif game_state == "OVER":
        # Draw dark overlay
        overlay = pygame.Surface(SIZE, pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        screen.blit(overlay, (0, 0))
        
        # Game Over Title
        over_title = font_large.render("GAME OVER", True, RED)
        screen.blit(over_title, (SIZE[0] // 2 - over_title.get_width() // 2, 60))
        
        # Winner declaration
        win_display = font.render(winner_text, True, YELLOW)
        screen.blit(win_display, (SIZE[0] // 2 - win_display.get_width() // 2, 140))
        
        # Final scores
        p1_final = font.render(f"Player 1 Final Score: {player1.points}", True, BLUE)
        p2_final = font.render(f"Player 2 Final Score: {player2.points}", True, RED)
        screen.blit(p1_final, (SIZE[0] // 2 - p1_final.get_width() // 2, 210))
        screen.blit(p2_final, (SIZE[0] // 2 - p2_final.get_width() // 2, 255))
        
        # Action instructions
        restart_text = font.render("Press R to Return to Main Menu", True, WHITE)
        screen.blit(restart_text, (SIZE[0] // 2 - restart_text.get_width() // 2, 330))

    pygame.display.flip()
    clock.tick(frame_rate)
    
pygame.quit()
