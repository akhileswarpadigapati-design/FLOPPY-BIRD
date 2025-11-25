"""
Floppy Bird (Flappy-like) — single-file Python game using pygame.
Controls:
  - SPACE : flap
  - R     : restart after game over
  - ESC   : quit
Requirements: pygame
"""

import pygame
import sys
import random
from dataclasses import dataclass

# ----------------- Config -----------------
WIDTH, HEIGHT = 400, 600
FPS = 60

BIRD_RADIUS = 14
BIRD_X = WIDTH // 4

GRAVITY = 0.5
FLAP_STRENGTH = -9.5
MAX_VELOCITY = 15

PIPE_WIDTH = 70
PIPE_GAP = 160
PIPE_SPACING = 170  # distance between successive pipes horizontally
PIPE_SPEED = 3.5

GROUND_HEIGHT = 80

FONT_NAME = "freesansbold.ttf"
HIGH_SCORE_FILE = "floppy_highscore.txt"
# ------------------------------------------

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Floppy Bird")
clock = pygame.time.Clock()

font = pygame.font.Font(FONT_NAME, 28)
small_font = pygame.font.Font(FONT_NAME, 18)


def load_highscore():
    try:
        with open(HIGH_SCORE_FILE, "r") as f:
            return int(f.read().strip() or 0)
    except Exception:
        return 0


def save_highscore(value):
    try:
        with open(HIGH_SCORE_FILE, "w") as f:
            f.write(str(int(value)))
    except Exception:
        pass


@dataclass
class Bird:
    x: int = BIRD_X
    y: float = HEIGHT // 2
    vel: float = 0.0
    radius: int = BIRD_RADIUS
    alive: bool = True

    def flap(self):
        self.vel = FLAP_STRENGTH

    def update(self):
        self.vel += GRAVITY
        if self.vel > MAX_VELOCITY:
            self.vel = MAX_VELOCITY
        self.y += self.vel

    def get_rect(self):
        return pygame.Rect(int(self.x - self.radius), int(self.y - self.radius),
                           self.radius * 2, self.radius * 2)


@dataclass
class Pipe:
    x: float
    gap_y: int
    width: int = PIPE_WIDTH
    gap: int = PIPE_GAP
    passed: bool = False

    def update(self):
        self.x -= PIPE_SPEED

    def top_rect(self):
        return pygame.Rect(int(self.x), 0, self.width, int(self.gap_y - self.gap // 2))

    def bottom_rect(self):
        return pygame.Rect(int(self.x), int(self.gap_y + self.gap // 2), self.width,
                           HEIGHT - (self.gap_y + self.gap // 2) - GROUND_HEIGHT)


def create_pipe(start_x):
    # gap_y random but keep inside bounds so pipes not too near edges
    margin = 60
    gap_y = random.randint(margin + PIPE_GAP // 2, HEIGHT - GROUND_HEIGHT - margin - PIPE_GAP // 2)
    return Pipe(x=start_x, gap_y=gap_y)


def draw_background():
    # sky
    screen.fill((135, 206, 235))
    # distant hills (simple)
    pygame.draw.ellipse(screen, (100, 180, 100), (-100, HEIGHT - 220, 400, 200))
    pygame.draw.ellipse(screen, (90, 170, 90), (150, HEIGHT - 240, 420, 240))


def draw_ground(offset):
    # simple scrolling ground
    ground_rect = pygame.Rect(0, HEIGHT - GROUND_HEIGHT, WIDTH, GROUND_HEIGHT)
    pygame.draw.rect(screen, (119, 85, 57), ground_rect)
    for i in range(-1, WIDTH // 40 + 3):
        x = (i * 40 + offset) % (WIDTH + 40) - 40
        pygame.draw.rect(screen, (100, 65, 40), (x, HEIGHT - GROUND_HEIGHT, 20, 12))


def draw_bird(bird: Bird, angle):
    # body
    pygame.draw.circle(screen, (255, 220, 0), (int(bird.x), int(bird.y)), bird.radius)
    # eye
    eye_x = bird.x + bird.radius // 3
    eye_y = bird.y - bird.radius // 3
    pygame.draw.circle(screen, (255, 255, 255), (int(eye_x), int(eye_y)), max(2, bird.radius // 4))
    pygame.draw.circle(screen, (0, 0, 0), (int(eye_x + 1), int(eye_y)), max(1, bird.radius // 8))
    # beak (triangle rotated by angle)
    beak_length = bird.radius + 4
    beak = [(bird.x + beak_length, bird.y),
            (bird.x + bird.radius // 2, bird.y - 6),
            (bird.x + bird.radius // 2, bird.y + 6)]
    pygame.draw.polygon(screen, (255, 140, 0), beak)


def check_collision(bird: Bird, pipes):
    brect = bird.get_rect()
    # ground or ceiling
    if bird.y - bird.radius <= 0 or bird.y + bird.radius >= HEIGHT - GROUND_HEIGHT:
        return True
    # pipes
    for p in pipes:
        if brect.colliderect(p.top_rect()) or brect.colliderect(p.bottom_rect()):
            return True
    return False


def draw_pipes(pipes):
    for p in pipes:
        top = p.top_rect()
        bottom = p.bottom_rect()
        pygame.draw.rect(screen, (34, 139, 34), top)
        pygame.draw.rect(screen, (34, 139, 34), bottom)
        # add inner darker edge to look nicer
        pygame.draw.rect(screen, (20, 100, 20), top.inflate(-8, -8))
        pygame.draw.rect(screen, (20, 100, 20), bottom.inflate(-8, -8))


def main():
    bird = Bird()
    pipes = []
    score = 0
    highscore = load_highscore()
    running = True
    game_started = False
    game_over = False

    # initial pipes
    for i in range(3):
        pipes.append(create_pipe(WIDTH + i * PIPE_SPACING))

    ground_offset = 0

    while running:
        dt = clock.tick(FPS) / 1000.0  # seconds per frame (not used but kept for completeness)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                save_highscore(highscore)
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    save_highscore(highscore)
                    pygame.quit()
                    sys.exit()
                if event.key == pygame.K_SPACE:
                    if not game_over:
                        bird.flap()
                        game_started = True
                    else:
                        # if game over, SPACE does nothing; user should press R to restart
                        pass
                if event.key == pygame.K_r and game_over:
                    # restart
                    bird = Bird()
                    pipes = []
                    for i in range(3):
                        pipes.append(create_pipe(WIDTH + i * PIPE_SPACING))
                    score = 0
                    game_over = False
                    game_started = False

        if not game_over and game_started:
            # update bird and pipes
            bird.update()
            for p in pipes:
                p.update()

            # remove off-screen pipes and add new ones
            if pipes and pipes[0].x + pipes[0].width < -50:
                pipes.pop(0)

            # ensure always at least 3 pipes ahead
            while len(pipes) < 4:
                last_x = pipes[-1].x if pipes else WIDTH
                pipes.append(create_pipe(last_x + PIPE_SPACING))

            # scoring: when bird passes a pipe
            for p in pipes:
                if not p.passed and p.x + p.width < bird.x:
                    p.passed = True
                    score += 1
                    if score > highscore:
                        highscore = score

            # collision
            if check_collision(bird, pipes):
                game_over = True
                bird.alive = False
                save_highscore(highscore)

        # Drawing
        draw_background()
        # pipes
        draw_pipes(pipes)

        # ground
        ground_offset -= PIPE_SPEED
        draw_ground(int(ground_offset))

        # bird tilt angle for look & feel (based on velocity)
        angle = max(-30, min(30, -bird.vel * 3))
        draw_bird(bird, angle)

        # scoreboard
        score_surf = font.render(str(score), True, (255, 255, 255))
        score_bg = score_surf.get_rect(center=(WIDTH // 2, 50))
        # small shadow
        screen.blit(font.render(str(score), True, (0, 0, 0)), score_bg.move(2, 2))
        screen.blit(score_surf, score_bg)

        # highscore
        hs_text = small_font.render(f"High: {highscore}", True, (255, 255, 255))
        screen.blit(hs_text, (8, 8))

        if not game_started:
            hint = small_font.render("Press SPACE to start", True, (255, 255, 255))
            rect = hint.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 60))
            screen.blit(hint, rect)

        if game_over:
            over_surf = font.render("Game Over", True, (255, 50, 50))
            over_rect = over_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 20))
            screen.blit(over_surf, over_rect)
            info = small_font.render("Press R to Restart  •  Esc to Quit", True, (255, 255, 255))
            info_rect = info.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 20))
            screen.blit(info, info_rect)

        pygame.display.flip()

    # end main loop


if _name_ == "_main_":
    try:
        main()
    except Exception as e:
        # provide a helpful error message (shouldn't normally happen)
        pygame.quit()
        print("An error occurred while running the game:", e)
        raise
