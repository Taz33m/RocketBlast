"""RocketBlast — one finger to fly, three to try again."""

import random
from pathlib import Path

import pygame

from HandTracking import Camera

ART = Path(__file__).parent / "img"
WIDTH, HEIGHT = 800, 900
GROUND = 768
SHIP_X = 160
WALL_WIDTH = 78
STEP = 1 / 120


class Flight:
    def __init__(self):
        self.y = GROUND / 2
        self.velocity = 0
        self.distance = 0
        self.score = 0
        self.state = "ready"
        self.walls = [(WIDTH, self.y)]

    def boost(self):
        if self.state in ("ready", "flying"):
            self.state = "flying"
            self.velocity = -345

    def pause(self):
        if self.state == "flying":
            self.state = "paused"
        elif self.state == "paused":
            self.state = "flying"

    def tick(self):
        if self.state != "flying":
            return

        self.velocity = min(520, self.velocity + 1000 * STEP)
        self.y += self.velocity * STEP
        speed = min(340, 215 + self.score * 7)
        previous = self.distance
        self.distance += speed * STEP

        # Wall positions are measured from launch, so each pair scores once.
        x, center = self.walls[-1]
        if x - self.distance < WIDTH - 380:
            center = max(185, min(580, center + random.randint(-105, 105)))
            self.walls.append((x + 380, center))

        if self.y < 22 or self.y > GROUND - 22:
            self.state = "over"
            return

        for x, center in self.walls:
            left = x - self.distance
            right = left + WALL_WIDTH
            if left < SHIP_X + 22 and right > SHIP_X - 22:
                if abs(self.y - center) + 22 > 116:
                    self.state = "over"
                    return
            if right < SHIP_X - 22 <= x + WALL_WIDTH - previous:
                self.score += 1
        if self.walls[0][0] + WALL_WIDTH < self.distance:
            self.walls.pop(0)


WHITE = (248, 248, 255)
GOLD = (255, 210, 79)
BLUE = (139, 211, 255)


class View:
    def __init__(self):
        self.screen = pygame.Surface((WIDTH, HEIGHT))
        self.fonts = {size: pygame.font.Font(None, size) for size in (26, 34, 56, 98)}

        def load(name):
            return pygame.image.load(ART / (name + ".png")).convert_alpha()

        self.stars = load("CaveBackground")
        self.floor = load("CaveFloor")
        self.wall = load("wall")
        self.top = pygame.transform.flip(self.wall, False, True)
        self.ship = load("Warbler1")
        self.restart = pygame.Rect(260, 496, 280, 62)

    def text(self, label, size, x, y, color=WHITE):
        image = self.fonts[size].render(label, True, color)
        self.screen.blit(image, image.get_rect(center=(x, y)))

    def scroll(self, image, offset, y):
        width = image.get_width()
        start = -int(offset % width)
        self.screen.blit(image, (start, y))
        self.screen.blit(image, (start + width, y))

    def draw(self, game, best, status):
        screen = self.screen
        screen.fill((6, 10, 31))
        self.scroll(self.stars, game.distance * .15, 0)
        for position, center in game.walls:
            x = round(position - game.distance)
            screen.blit(self.top, (x, center - 116 - self.top.get_height()))
            screen.blit(self.wall, (x, center + 116))
            for edge in (center - 116, center + 116):
                pygame.draw.line(screen, GOLD, (x, edge), (x + WALL_WIDTH, edge), 4)

        self.scroll(self.floor, game.distance, GROUND)
        y = round(game.y)
        slope = game.velocity / 850
        for i in range(1, 10):
            offset = 24 + i * 8
            point = (SHIP_X - offset, y - round(offset * slope))
            pygame.draw.circle(screen, (255, 200 - i * 14, 55), point, 10 - i)
        rocket = pygame.transform.rotozoom(self.ship, -45 - slope * 54, 0.9)
        screen.blit(rocket, rocket.get_rect(center=(SHIP_X, y)))

        pygame.draw.rect(screen, (15, 24, 49), (0, GROUND, WIDTH, 66))
        self.text("C  /  " + status, 26, 205, 801, BLUE)
        self.text("SPACE  Boost       P  Pause       M  Sound", 26, 585, 801)
        for x, label in [(95, f"SCORE  {game.score}"), (705, f"BEST  {best}")]:
            pygame.draw.rect(screen, (15, 24, 49), (x - 80, 16, 160, 46), border_radius=14)
            self.text(label, 34, x, 40, GOLD)

        if game.state == "ready":
            pygame.draw.rect(screen, (0, 0, 0), (110, 162, 580, 156))
            self.text("ROCKETBLAST", 98, 400, 220, GOLD)
            self.text("Fly through the gaps between the rocks.", 34, 400, 290)
            self.text("Press Space or click to launch", 34, 440, 384)
            self.text("Press C for camera controls", 34, 400, 545, BLUE)
            self.text("One finger to boost   /   Three to restart", 26, 400, 585)
        elif game.state in ("paused", "over"):
            pygame.draw.rect(screen, (15, 24, 49), (145, 245, 510, 350), border_radius=28)
            if game.state == "paused":
                self.text("PAUSED", 56, 400, 364, GOLD)
                self.text("Press P to resume", 34, 400, 438)
            else:
                self.text("FLIGHT OVER", 56, 400, 320, GOLD)
                self.text(f"Score  {game.score}     Best  {best}", 34, 400, 392)
                self.text("Press R or show three fingers", 26, 400, 450, BLUE)
                pygame.draw.rect(screen, GOLD, self.restart, border_radius=16)
                self.text("Try again", 34, 400, 527, (15, 24, 49))


def main():
    pygame.init()
    height = min(HEIGHT, int(pygame.display.Info().current_h * .85))
    window = pygame.display.set_mode((height * WIDTH // HEIGHT, height))
    pygame.display.set_caption("RocketBlast")
    view = View()
    sound = pygame.mixer.Sound(ART / "jump.wav") if pygame.mixer.get_init() else None
    muted = False
    clock = pygame.time.Clock()
    game = Flight()
    camera = None
    best = 0
    elapsed = 0
    running = True
    try:
        while running:
            elapsed += min(clock.tick(60) / 1000, .1)
            boost = restart = False
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.WINDOWFOCUSLOST and game.state == "flying":
                    game.pause()
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        boost = True
                    elif event.key == pygame.K_r:
                        restart = True
                    elif event.key == pygame.K_p:
                        game.pause()
                    elif event.key == pygame.K_m:
                        muted = not muted
                    elif event.key == pygame.K_c:
                        if camera:
                            camera.close()
                            camera = None
                        else:
                            camera = Camera()
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    x, y = event.pos
                    restart = view.restart.collidepoint(x * WIDTH / window.get_width(),
                                                       y * HEIGHT / height)
                    boost = game.state != "over"

            if camera:
                while not camera.actions.empty():
                    gesture = camera.actions.get()
                    boost |= gesture == 1
                    restart |= gesture == 3

            if restart and game.state == "over":
                game = Flight()
            elif boost and game.state in ("ready", "flying"):
                game.boost()
                if sound and not muted:
                    sound.play()

            while elapsed >= STEP:
                game.tick()
                elapsed -= STEP
            best = max(best, game.score)
            view.draw(game, best, camera.status if camera else "Camera off")
            pygame.transform.smoothscale(view.screen, window.get_size(), window)
            pygame.display.flip()
    finally:
        if camera:
            camera.close()
        pygame.quit()


if __name__ == "__main__":
    main()
