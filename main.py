import math
import random
import sys
from dataclasses import dataclass
import pathlib

import pygame


WIDTH = 800
HEIGHT = 600
FPS = 60
BG_COLOR = (20, 20, 24)
PLAYER_COLOR = (80, 200, 120)
ENEMY_COLOR = (220, 90, 90)
BULLET_COLOR = (240, 230, 120)
TEXT_COLOR = (230, 230, 240)
BUTTON_COLOR = (60, 120, 200)
BUTTON_TEXT_COLOR = (240, 240, 250)
BUTTON_BORDER = (20, 40, 80)

PLAYER_SPEED = 3.2
ENEMY_SPEED = 2.2
BULLET_SPEED = 6.5
BULLET_RADIUS = 4
COOLDOWN_MS = 350
MAX_ENEMIES = 5
ENEMY_SPAWN_MS = 1500


@dataclass
class Tank:
    x: float
    y: float
    angle: float
    speed: float
    size: int
    color: tuple
    cooldown_until: int = 0
    alive: bool = True

    def rect(self) -> pygame.Rect:
        return pygame.Rect(self.x - self.size, self.y - self.size, self.size * 2, self.size * 2)

    def forward_vector(self) -> tuple:
        return math.cos(self.angle), math.sin(self.angle)


@dataclass
class Bullet:
    x: float
    y: float
    vx: float
    vy: float
    owner: str
    alive: bool = True


class Game:
    def __init__(self) -> None:
        pygame.init()
        pygame.display.set_caption("Tank Battle")
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        # Robust font initialization: prefer SysFont but fall back to a bundled TTF or the default font
        try:
            self.font = pygame.font.SysFont("consolas", 20)
        except Exception:
            # try loading a local TTF (./fonts/consolas.ttf) if provided
            font_path = pathlib.Path(__file__).parent / "fonts" / "consolas.ttf"
            if font_path.exists():
                try:
                    self.font = pygame.font.Font(str(font_path), 20)
                except Exception:
                    self.font = pygame.font.Font(None, 20)
            else:
                self.font = pygame.font.Font(None, 20)
        # rect for the continue button (set when drawing game over screen)
        self.continue_button_rect: pygame.Rect | None = None
        self.reset()

    def reset(self) -> None:
        self.player = Tank(WIDTH / 2, HEIGHT / 2, 0.0, PLAYER_SPEED, 18, PLAYER_COLOR)
        self.enemies: list[Tank] = []
        self.bullets: list[Bullet] = []
        self.score = 0
        self.game_over = False
        self.last_spawn = 0
        self.continue_button_rect = None

    def spawn_enemy(self) -> None:
        spawn_side = random.choice(["top", "bottom", "left", "right"])
        if spawn_side == "top":
            x, y = random.randint(40, WIDTH - 40), 30
        elif spawn_side == "bottom":
            x, y = random.randint(40, WIDTH - 40), HEIGHT - 30
        elif spawn_side == "left":
            x, y = 30, random.randint(40, HEIGHT - 40)
        else:
            x, y = WIDTH - 30, random.randint(40, HEIGHT - 40)
        angle = math.atan2(self.player.y - y, self.player.x - x)
        self.enemies.append(Tank(x, y, angle, ENEMY_SPEED, 16, ENEMY_COLOR))

    def handle_player_input(self) -> None:
        keys = pygame.key.get_pressed()
        turn_speed = 0.06
        if keys[pygame.K_LEFT]:
            self.player.angle -= turn_speed
        if keys[pygame.K_RIGHT]:
            self.player.angle += turn_speed
        if keys[pygame.K_UP]:
            dx, dy = self.player.forward_vector()
            self.player.x += dx * self.player.speed
            self.player.y += dy * self.player.speed
        if keys[pygame.K_DOWN]:
            dx, dy = self.player.forward_vector()
            self.player.x -= dx * self.player.speed * 0.8
            self.player.y -= dy * self.player.speed * 0.8

    def keep_in_bounds(self, tank: Tank) -> None:
        tank.x = max(tank.size, min(WIDTH - tank.size, tank.x))
        tank.y = max(tank.size, min(HEIGHT - tank.size, tank.y))

    def shoot(self, tank: Tank, owner: str) -> None:
        now = pygame.time.get_ticks()
        if now < tank.cooldown_until:
            return
        tank.cooldown_until = now + COOLDOWN_MS
        dx, dy = tank.forward_vector()
        bullet = Bullet(
            x=tank.x + dx * (tank.size + 8),
            y=tank.y + dy * (tank.size + 8),
            vx=dx * BULLET_SPEED,
            vy=dy * BULLET_SPEED,
            owner=owner,
        )
        self.bullets.append(bullet)

    def update_enemies(self) -> None:
        for enemy in self.enemies:
            if not enemy.alive:
                continue
            target_angle = math.atan2(self.player.y - enemy.y, self.player.x - enemy.x)
            enemy.angle = target_angle
            dx, dy = enemy.forward_vector()
            enemy.x += dx * enemy.speed
            enemy.y += dy * enemy.speed
            if random.random() < 0.01:
                self.shoot(enemy, "enemy")
            self.keep_in_bounds(enemy)

    def update_bullets(self) -> None:
        for bullet in self.bullets:
            if not bullet.alive:
                continue
            bullet.x += bullet.vx
            bullet.y += bullet.vy
            if bullet.x < 0 or bullet.x > WIDTH or bullet.y < 0 or bullet.y > HEIGHT:
                bullet.alive = False

    def check_collisions(self) -> None:
        player_rect = self.player.rect()
        for bullet in self.bullets:
            if not bullet.alive:
                continue
            bullet_rect = pygame.Rect(
                bullet.x - BULLET_RADIUS,
                bullet.y - BULLET_RADIUS,
                BULLET_RADIUS * 2,
                BULLET_RADIUS * 2,
            )
            if bullet.owner == "enemy" and bullet_rect.colliderect(player_rect):
                self.game_over = True
                bullet.alive = False
            if bullet.owner == "player":
                for enemy in self.enemies:
                    if enemy.alive and bullet_rect.colliderect(enemy.rect()):
                        enemy.alive = False
                        bullet.alive = False
                        self.score += 1
                        break

    def purge(self) -> None:
        self.enemies = [enemy for enemy in self.enemies if enemy.alive]
        self.bullets = [bullet for bullet in self.bullets if bullet.alive]

    def draw_tank(self, tank: Tank) -> None:
        rect = tank.rect()
        pygame.draw.rect(self.screen, tank.color, rect, border_radius=4)
        dx, dy = tank.forward_vector()
        barrel_start = (tank.x, tank.y)
        barrel_end = (tank.x + dx * (tank.size + 8), tank.y + dy * (tank.size + 8))
        pygame.draw.line(self.screen, (30, 30, 30), barrel_start, barrel_end, 4)

    def draw_continue_button(self) -> None:
        # create a button surface and rect centered below the game over message
        text = self.font.render("Continue", True, BUTTON_TEXT_COLOR)
        padding_x = 14
        padding_y = 8
        button_w = text.get_width() + padding_x * 2
        button_h = text.get_height() + padding_y * 2
        button_x = WIDTH // 2 - button_w // 2
        button_y = HEIGHT // 2 + 10
        rect = pygame.Rect(button_x, button_y, button_w, button_h)
        # draw button background and border
        pygame.draw.rect(self.screen, BUTTON_COLOR, rect, border_radius=6)
        pygame.draw.rect(self.screen, BUTTON_BORDER, rect, width=2, border_radius=6)
        # blit text centered
        text_x = button_x + (button_w - text.get_width()) // 2
        text_y = button_y + (button_h - text.get_height()) // 2
        self.screen.blit(text, (text_x, text_y))
        self.continue_button_rect = rect

    def draw(self) -> None:
        self.screen.fill(BG_COLOR)
        for enemy in self.enemies:
            if enemy.alive:
                self.draw_tank(enemy)
        self.draw_tank(self.player)
        for bullet in self.bullets:
            pygame.draw.circle(self.screen, BULLET_COLOR, (int(bullet.x), int(bullet.y)), BULLET_RADIUS)
        score_text = self.font.render(f"Score: {self.score}", True, TEXT_COLOR)
        self.screen.blit(score_text, (12, 10))
        if self.game_over:
            msg = self.font.render("Game Over - Press R to restart", True, TEXT_COLOR)
            msg_x = WIDTH / 2 - msg.get_width() / 2
            msg_y = HEIGHT / 2 - 40
            self.screen.blit(msg, (msg_x, msg_y))
            # draw clickable continue button
            self.draw_continue_button()
        pygame.display.flip()

    def run(self) -> None:
        running = True
        while running:
            dt = self.clock.tick(FPS)
            now = pygame.time.get_ticks()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    if event.key == pygame.K_SPACE and not self.game_over:
                        self.shoot(self.player, "player")
                    if event.key == pygame.K_r and self.game_over:
                        self.reset()
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if self.game_over and self.continue_button_rect is not None:
                        if self.continue_button_rect.collidepoint(event.pos):
                            self.reset()

            if not self.game_over:
                self.handle_player_input()
                self.keep_in_bounds(self.player)
                if len(self.enemies) < MAX_ENEMIES and now - self.last_spawn > ENEMY_SPAWN_MS:
                    self.spawn_enemy()
                    self.last_spawn = now
                self.update_enemies()
                self.update_bullets()
                self.check_collisions()
                self.purge()

            self.draw()

        pygame.quit()
        sys.exit(0)


if __name__ == "__main__":
    Game().run()
