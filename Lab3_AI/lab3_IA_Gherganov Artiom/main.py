import pygame

from bird import Bird
from config import (
    WIDTH, HEIGHT, BIRD_COUNT, FPS, BACKGROUND_COLOR,
    NEIGHBOR_RADIUS, COHESION_WEIGHT, ALIGNMENT_WEIGHT, SEPARATION_WEIGHT
)

PANEL_WIDTH = 340
SCREEN_WIDTH = WIDTH + PANEL_WIDTH
PANEL_BG = (31, 39, 57)
TEXT = (237, 243, 250)
MUTED = (171, 185, 205)
ACCENT = (100, 200, 255)


class Slider:
    def __init__(self, label, description, x, y, minimum, maximum, step, value):
        self.label = label
        self.description = description
        self.track = pygame.Rect(x, y + 42, 270, 8)
        self.minimum = minimum
        self.maximum = maximum
        self.step = step
        self.value = value
        self.dragging = False

    def set_value(self, value):
        steps = round((max(self.minimum, min(self.maximum, value)) - self.minimum) / self.step)
        self.value = round(self.minimum + steps * self.step, 5)

    def set_from_mouse(self, mouse_x):
        ratio = max(0.0, min(1.0, (mouse_x - self.track.x) / self.track.width))
        self.set_value(self.minimum + ratio * (self.maximum - self.minimum))

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            hitbox = self.track.inflate(18, 30)
            if hitbox.collidepoint(event.pos):
                self.dragging = True
                self.set_from_mouse(event.pos[0])
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            self.set_from_mouse(event.pos[0])
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.dragging = False

    def draw(self, screen, font, small_font):
        label = font.render(self.label, True, TEXT)
        value = font.render(f'{self.value:.3f}' if self.step < 1 else str(int(self.value)), True, ACCENT)
        screen.blit(label, (self.track.x, self.track.y - 40))
        screen.blit(value, (self.track.right - value.get_width(), self.track.y - 40))
        pygame.draw.rect(screen, (78, 91, 112), self.track, border_radius=4)
        ratio = (self.value - self.minimum) / (self.maximum - self.minimum)
        fill = self.track.copy()
        fill.width = round(self.track.width * ratio)
        if fill.width:
            pygame.draw.rect(screen, ACCENT, fill, border_radius=4)
        pygame.draw.circle(screen, (242, 249, 255), (round(self.track.x + ratio * self.track.width), self.track.centery), 10)
        screen.blit(small_font.render(self.description, True, MUTED), (self.track.x, self.track.bottom + 14))


def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, HEIGHT))
    pygame.display.set_caption('Boids - Simulation with Control Panel')
    clock = pygame.time.Clock()
    font = pygame.font.SysFont('arial', 19)
    small = pygame.font.SysFont('arial', 15)
    title_font = pygame.font.SysFont('arial', 25, bold=True)

    birds = [Bird() for _ in range(BIRD_COUNT)]
    x = WIDTH + 34
    sliders = {
        'count': Slider('Bird count', 'Number of birds (10 to 150)', x, 95, 10, 150, 1, BIRD_COUNT),
        'radius': Slider('Neighbor radius', 'How far a bird sees neighbors', x, 185, 10, 250, 10, NEIGHBOR_RADIUS),
        'cohesion': Slider('Cohesion', 'Move toward nearby birds', x, 275, 0, 0.1, 0.005, COHESION_WEIGHT),
        'alignment': Slider('Alignment', 'Match neighbors direction', x, 365, 0, 0.3, 0.01, ALIGNMENT_WEIGHT),
        'separation': Slider('Separation', 'Keep distance from other birds', x, 455, 0, 1, 0.05, SEPARATION_WEIGHT),
    }
    defaults = {
        'count': BIRD_COUNT, 'radius': NEIGHBOR_RADIUS,
        'cohesion': COHESION_WEIGHT, 'alignment': ALIGNMENT_WEIGHT,
        'separation': SEPARATION_WEIGHT
    }
    buttons = {
        'pause': pygame.Rect(x, 555, 130, 44),
        'reset': pygame.Rect(x + 140, 555, 130, 44),
        'new': pygame.Rect(x, 611, 270, 44),
    }
    running, paused, steps = True, False, 0

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            for slider in sliders.values():
                slider.handle_event(event)
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if buttons['pause'].collidepoint(event.pos):
                    paused = not paused
                elif buttons['reset'].collidepoint(event.pos):
                    for name, value in defaults.items():
                        sliders[name].set_value(value)
                elif buttons['new'].collidepoint(event.pos):
                    birds = [Bird() for _ in range(int(sliders['count'].value))]
                    steps, paused = 0, False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    paused = not paused
                elif event.key == pygame.K_UP:
                    sliders['radius'].set_value(sliders['radius'].value + 10)
                elif event.key == pygame.K_DOWN:
                    sliders['radius'].set_value(sliders['radius'].value - 10)
                elif event.key in (pygame.K_1, pygame.K_2):
                    sliders['cohesion'].set_value(sliders['cohesion'].value + (0.005 if event.key == pygame.K_1 else -0.005))
                elif event.key in (pygame.K_3, pygame.K_4):
                    sliders['alignment'].set_value(sliders['alignment'].value + (0.01 if event.key == pygame.K_3 else -0.01))
                elif event.key in (pygame.K_5, pygame.K_6):
                    sliders['separation'].set_value(sliders['separation'].value + (0.05 if event.key == pygame.K_5 else -0.05))
                elif event.key == pygame.K_r:
                    for name, value in defaults.items():
                        sliders[name].set_value(value)
                elif event.key == pygame.K_n:
                    birds = [Bird() for _ in range(int(sliders['count'].value))]
                    steps, paused = 0, False

        # Apply bird-count slider immediately without restarting the simulation.
        target_count = int(sliders['count'].value)
        if len(birds) < target_count:
            birds.extend(Bird() for _ in range(target_count - len(birds)))
        elif len(birds) > target_count:
            del birds[target_count:]

        if not paused:
            for bird in birds:
                bird.apply_boids(
                    birds, sliders['cohesion'].value, sliders['alignment'].value,
                    sliders['separation'].value, sliders['radius'].value
                )
            for bird in birds:
                bird.update()
            steps += 1

        screen.fill(BACKGROUND_COLOR)
        for bird in birds:
            bird.draw(screen)
        screen.blit(font.render(f'Steps: {steps}    Birds: {len(birds)}', True, TEXT), (18, 18))
        if paused:
            screen.blit(title_font.render('PAUSED', True, (255, 202, 106)), (WIDTH // 2 - 50, 18))

        pygame.draw.rect(screen, PANEL_BG, (WIDTH, 0, PANEL_WIDTH, HEIGHT))
        pygame.draw.line(screen, (75, 89, 110), (WIDTH, 0), (WIDTH, HEIGHT), 2)
        screen.blit(title_font.render('Boids Controls', True, TEXT), (x, 30))
        screen.blit(small.render('Drag sliders to change settings live', True, MUTED), (x, 66))
        for slider in sliders.values():
            slider.draw(screen, font, small)
        mouse = pygame.mouse.get_pos()
        for key, rect in buttons.items():
            hover = rect.collidepoint(mouse)
            pygame.draw.rect(screen, (64, 113, 152) if hover else (53, 83, 113), rect, border_radius=8)
            caption = ('Resume' if paused else 'Pause') if key == 'pause' else ('Reset' if key == 'reset' else 'New simulation')
            surface = font.render(caption, True, TEXT)
            screen.blit(surface, surface.get_rect(center=rect.center))
        screen.blit(small.render('Keyboard shortcuts still work', True, MUTED), (x, 671))
        pygame.display.flip()
        clock.tick(FPS)
    pygame.quit()


if __name__ == '__main__':
    main()
