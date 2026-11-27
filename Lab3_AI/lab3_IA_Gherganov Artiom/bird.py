import random
import pygame

from config import (
    WIDTH, HEIGHT,
    MAX_SPEED, MAX_FORCE,
    SEPARATION_RADIUS,
    BIRD_COLOR
)


class Bird:
    def __init__(self):
        self.position = pygame.Vector2(
            random.uniform(0, WIDTH),
            random.uniform(0, HEIGHT)
        )

        self.velocity = pygame.Vector2(
            random.uniform(-1, 1),
            random.uniform(-1, 1)
        )

        if self.velocity.length_squared() == 0:
            self.velocity = pygame.Vector2(1, 0)

        self.velocity.scale_to_length(MAX_SPEED)

        self.acceleration = pygame.Vector2(0, 0)

    # Кратчайший вектор с учетом циклических границ
    def difference_to(self, other):
        dx = other.position.x - self.position.x
        dy = other.position.y - self.position.y

        if dx > WIDTH / 2:
            dx -= WIDTH
        elif dx < -WIDTH / 2:
            dx += WIDTH

        if dy > HEIGHT / 2:
            dy -= HEIGHT
        elif dy < -HEIGHT / 2:
            dy += HEIGHT

        return pygame.Vector2(dx, dy)

    # Преобразование направления в управляющую силу
    def steer(self, desired):
        if desired.length_squared() == 0:
            return pygame.Vector2(0, 0)

        desired = desired.normalize() * MAX_SPEED
        steering = desired - self.velocity

        if steering.length() > MAX_FORCE:
            steering.scale_to_length(MAX_FORCE)

        return steering

    # Центрирование
    def cohesion(self, birds, neighbor_radius):
        center_direction = pygame.Vector2(0, 0)
        count = 0

        for other in birds:
            if other is self:
                continue

            difference = self.difference_to(other)
            distance = difference.length()

            if distance < neighbor_radius:
                center_direction += difference
                count += 1

        if count == 0:
            return pygame.Vector2(0, 0)

        center_direction /= count
        return self.steer(center_direction)

    # Выравнивание
    def alignment(self, birds, neighbor_radius):
        average_velocity = pygame.Vector2(0, 0)
        count = 0

        for other in birds:
            if other is self:
                continue

            distance = self.difference_to(other).length()

            if distance < neighbor_radius:
                average_velocity += other.velocity
                count += 1

        if count == 0:
            return pygame.Vector2(0, 0)

        average_velocity /= count
        return self.steer(average_velocity)

    # Разделение
    def separation(self, birds):
        separation_force = pygame.Vector2(0, 0)
        count = 0

        for other in birds:
            if other is self:
                continue

            difference = self.difference_to(other)
            distance = difference.length()

            if distance < SEPARATION_RADIUS:
                if distance > 0.001:
                    # Отталкивание сильнее на малом расстоянии
                    separation_force -= (
                        difference / (distance * distance)
                    )
                else:
                    # Случай совпадения координат
                    separation_force += pygame.Vector2(
                        random.uniform(-1, 1),
                        random.uniform(-1, 1)
                    )

                count += 1

        if count == 0:
            return pygame.Vector2(0, 0)

        separation_force /= count
        return self.steer(separation_force)

    # Алгоритм Boids
    def apply_boids(
        self,
        birds,
        cohesion_weight,
        alignment_weight,
        separation_weight,
        neighbor_radius
    ):
        cohesion_force = self.cohesion(
            birds, neighbor_radius
        )

        alignment_force = self.alignment(
            birds, neighbor_radius
        )

        separation_force = self.separation(birds)

        acceleration = (
            cohesion_force * cohesion_weight
            + alignment_force * alignment_weight
            + separation_force * separation_weight
        )

        if acceleration.length() > MAX_FORCE:
            acceleration.scale_to_length(MAX_FORCE)

        self.acceleration = acceleration

    # Обновление движения
    def update(self):
        self.velocity += self.acceleration

        if self.velocity.length() > MAX_SPEED:
            self.velocity.scale_to_length(MAX_SPEED)

        self.position += self.velocity

        self.position.x %= WIDTH
        self.position.y %= HEIGHT

        self.acceleration = pygame.Vector2(0, 0)

    # Отрисовка птицы
    def draw(self, screen):
        if self.velocity.length_squared() == 0:
            return

        direction = self.velocity.normalize()

        perpendicular = pygame.Vector2(
            -direction.y,
            direction.x
        )

        tip = self.position + direction * 12

        left = (
            self.position
            - direction * 8
            + perpendicular * 5
        )

        right = (
            self.position
            - direction * 8
            - perpendicular * 5
        )

        pygame.draw.polygon(
            screen,
            BIRD_COLOR,
            [tip, left, right]
        )
