from __future__ import annotations

from dataclasses import dataclass, field
from random import choice, randint

from src.config import Config


@dataclass
class Player:
    x: float
    y: float
    w: int
    h: int
    velocity_y: float = 0
    on_ground: bool = True
    walk_frame: int = 0

    @property
    def rect(self) -> tuple[int, int, int, int]:
        return (int(self.x) + 14, int(self.y) + 8, self.w - 28, self.h - 12)


@dataclass
class Obstacle:
    kind: str
    x: float
    y: float
    w: int
    h: int
    frame: int = 0

    @property
    def rect(self) -> tuple[int, int, int, int]:
        inset_x = 12 if self.kind == "fly" else 8
        return (int(self.x) + inset_x, int(self.y) + 8, self.w - inset_x * 2, self.h - 14)


@dataclass
class GameState:
    config: Config
    player_size: tuple[int, int]
    snail_size: tuple[int, int]
    fly_size: tuple[int, int]
    player: Player = field(init=False)
    obstacles: list[Obstacle] = field(default_factory=list)
    score: int = 0
    high_score: int = 0
    speed: float = 0
    elapsed: float = 0
    spawn_timer: float = 0
    next_spawn: float = 1.0
    running: bool = False
    game_over: bool = False
    paused: bool = False
    quit_confirm: bool = False

    def __post_init__(self) -> None:
        self.player = Player(
            self.config.player_x,
            self.config.ground_y - self.player_size[1],
            self.player_size[0],
            self.player_size[1],
        )
        self.reset()

    def reset(self) -> None:
        self.obstacles.clear()
        self.score = 0
        self.speed = self.config.base_speed
        self.elapsed = 0
        self.spawn_timer = 0
        self.next_spawn = self._next_spawn_seconds()
        self.running = True
        self.game_over = False
        self.paused = False
        self.quit_confirm = False
        self.player.y = self.config.ground_y - self.player.h
        self.player.velocity_y = 0
        self.player.on_ground = True

    def jump(self) -> None:
        if self.running and not self.paused and self.player.on_ground:
            self.player.velocity_y = self.config.jump_velocity
            self.player.on_ground = False
    
    def pause(self) -> None:
        if self.running and not self.game_over:
            self.paused = True
    
    def resume(self) -> None:
        self.paused = False
        self.quit_confirm = False

    def ask_quit(self) -> None:
        self.quit_confirm = True
        self.pause()

    def update(self, dt: float) -> None:
        if not self.running or self.paused:
            return
        self.elapsed += dt
        self.score = int(self.elapsed * 10)
        self.speed = min(
            self.config.max_speed,
            self.config.base_speed + self.elapsed * self.config.speed_ramp,
        )
        self._update_player(dt)
        self._update_obstacles(dt)
        self._spawn_if_ready(dt)
        if self._collides():
            self.running = False
            self.game_over = True
            self.high_score = max(self.high_score, self.score)

    def _update_player(self, dt: float) -> None:
        if not self.player.on_ground:
            self.player.velocity_y += self.config.gravity * dt
            self.player.y += self.player.velocity_y * dt
            floor = self.config.ground_y - self.player.h
            if self.player.y >= floor:
                self.player.y = floor
                self.player.velocity_y = 0
                self.player.on_ground = True
        self.player.walk_frame = int(self.elapsed * 10) % 2

    def _update_obstacles(self, dt: float) -> None:
        for obstacle in self.obstacles:
            obstacle.x -= self.speed * dt
            obstacle.frame = int(self.elapsed * 8) % 2
        self.obstacles = [o for o in self.obstacles if o.x + o.w > -20]

    def _spawn_if_ready(self, dt: float) -> None:
        self.spawn_timer += dt
        if self.spawn_timer < self.next_spawn:
            return
        self.spawn_timer = 0
        self.next_spawn = self._next_spawn_seconds()
        kind = choice(("snail", "snail", "fly"))
        size = self.fly_size if kind == "fly" else self.snail_size
        y = self.config.ground_y - size[1]
        if kind == "fly":
            y -= choice((64, 118, 158))
        self.obstacles.append(Obstacle(kind, self.config.width + 40, y, size[0], size[1]))

    def _next_spawn_seconds(self) -> float:
        ms = randint(self.config.spawn_min_ms, self.config.spawn_max_ms)
        return ms / 1000

    def _collides(self) -> bool:
        return any(rects_overlap(self.player.rect, obstacle.rect) for obstacle in self.obstacles)


def rects_overlap(a: tuple[int, int, int, int], b: tuple[int, int, int, int]) -> bool:
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    return ax < bx + bw and ax + aw > bx and ay < by + bh and ay + ah > by
