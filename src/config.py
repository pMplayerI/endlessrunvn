from dataclasses import dataclass


@dataclass(frozen=True)
class Config:
    width: int = 1280
    height: int = 720
    title: str = "Endless Run"
    fps: int = 60
    gravity: int = 2250
    jump_velocity: int = -820
    ground_y: int = 560
    player_x: int = 150
    player_scale: float = 1.15
    obstacle_scale: float = 0.95
    base_speed: int = 470
    max_speed: int = 1050
    speed_ramp: float = 9.5
    spawn_min_ms: int = 760
    spawn_max_ms: int = 1420
    sky_color: tuple[int, int, int] = (132, 206, 235)
    text_color: tuple[int, int, int] = (38, 48, 64)
    accent_color: tuple[int, int, int] = (255, 184, 77)
    danger_color: tuple[int, int, int] = (230, 88, 88)
