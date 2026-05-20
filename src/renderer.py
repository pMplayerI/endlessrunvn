from __future__ import annotations

import pygame

from src.assets import load_font, load_image
from src.config import Config
from src.game import GameState


class Renderer:
    def __init__(self, screen: pygame.Surface, config: Config) -> None:
        self.screen = screen
        self.config = config
        self.canvas = pygame.Surface((config.width, config.height)).convert()
        self.backdrop = pygame.Surface((config.width, config.height)).convert()
        self.overlay_active = False
        self.sky = pygame.transform.smoothscale(
            load_image("background", "Sky.png"), (config.width, config.height)
        )
        ground = load_image("background", "Ground.png")
        self.ground = pygame.transform.smoothscale(
            ground, (config.width, max(ground.get_height(), 76))
        )
        self.player_walk = [
            load_image("player", "player_walk_1.png", scale=config.player_scale, smooth=False),
            load_image("player", "player_walk_2.png", scale=config.player_scale, smooth=False),
        ]
        self.player_jump = load_image("player", "jump.png", scale=config.player_scale, smooth=False)
        self.player_stand = load_image("player", "player_stand.png", scale=config.player_scale, smooth=False)
        self.snail = [
            load_image("snail", "snail1.png", scale=config.obstacle_scale, smooth=False),
            load_image("snail", "snail2.png", scale=config.obstacle_scale, smooth=False),
        ]
        self.fly = [
            load_image("fly", "Fly1.png", scale=config.obstacle_scale, smooth=False),
            load_image("fly", "Fly2.png", scale=config.obstacle_scale, smooth=False),
        ]
        self.title_font = load_font(88)
        self.ui_font = load_font(41)
        self.hud_font = load_font(23)
        self.small_font = load_font(31)

    @property
    def player_size(self) -> tuple[int, int]:
        return self.player_walk[0].get_size()

    @property
    def snail_size(self) -> tuple[int, int]:
        return self.snail[0].get_size()

    @property
    def fly_size(self) -> tuple[int, int]:
        return self.fly[0].get_size()

    def set_screen(self, screen: pygame.Surface) -> None:
        self.screen = screen

    def draw(self, state: GameState) -> None:
        self.overlay_active = state.quit_confirm or state.paused or state.game_over
        self._background(state, self.backdrop)
        self.canvas.blit(self.backdrop, (0, 0))
        self._player(state)
        self._obstacles(state)
        self._hud(state)
        if state.quit_confirm:
            self._confirm_quit_overlay(state)
        elif state.paused:
            self._pause_overlay(state)
        elif state.game_over:
            self._game_over_overlay(state)
        self._present()

    def _background(self, state: GameState, surface: pygame.Surface) -> None:
        surface.blit(self.sky, (0, 0))
        sun = pygame.Surface((150, 150), pygame.SRCALPHA)
        pygame.draw.circle(sun, (255, 215, 112, 105), (75, 75), 70)
        pygame.draw.circle(sun, (255, 226, 132, 210), (75, 75), 44)
        surface.blit(sun, (980, 64))
        for i in range(9):
            x = (i * 210 - int(state.elapsed * (26 + i * 5))) % (self.config.width + 280) - 190
            y = 72 + (i % 4) * 58
            self._cloud(surface, x, y, 64 + i * 6)
        pygame.draw.rect(surface, (114, 206, 121), (0, self.config.ground_y + 44, self.config.width, 142))
        pygame.draw.rect(surface, (74, 181, 104), (0, self.config.ground_y + 64, self.config.width, 122))
        ground_y = self.config.ground_y - 4
        offset = -int(state.elapsed * state.speed) % self.config.width
        surface.blit(self.ground, (offset, ground_y))
        surface.blit(self.ground, (offset - self.config.width, ground_y))
        surface.blit(self.ground, (offset + self.config.width, ground_y))
        pygame.draw.line(surface, (43, 128, 76), (0, self.config.ground_y + 50), (self.config.width, self.config.ground_y + 50), 4)

    def _cloud(self, surface: pygame.Surface, x: int, y: int, size: int) -> None:
        surf = pygame.Surface((size * 2, size), pygame.SRCALPHA)
        color = (255, 255, 255, 170)
        pygame.draw.ellipse(surf, color, (0, size // 3, size, size // 2))
        pygame.draw.ellipse(surf, color, (size // 3, 0, size, size))
        pygame.draw.ellipse(surf, color, (size, size // 4, size, size // 2))
        surface.blit(surf, (x, y))

    def _player(self, state: GameState) -> None:
        if state.game_over:
            image = self.player_stand
        elif not state.player.on_ground:
            image = self.player_jump
        else:
            image = self.player_walk[state.player.walk_frame]
        pos = (int(state.player.x), int(state.player.y))
        self._shadow(pos[0] + image.get_width() // 2, self.config.ground_y + 9, image.get_width() // 2)
        self.canvas.blit(image, pos)

    def _obstacles(self, state: GameState) -> None:
        for obstacle in state.obstacles:
            images = self.fly if obstacle.kind == "fly" else self.snail
            image = images[obstacle.frame]
            if obstacle.kind == "snail":
                self._shadow(int(obstacle.x + obstacle.w // 2), self.config.ground_y + 8, obstacle.w // 2)
            self.canvas.blit(image, (int(obstacle.x), int(obstacle.y)))

    def _hud(self, state: GameState) -> None:
        self._pill(f"Điểm {state.score:05d}", 44, 22, self.config.accent_color, self.hud_font)
        self._pill(f"Tốc độ {int(state.speed)}", 560, 22, (210, 238, 255), self.hud_font)
        self._pill(f"Kỷ lục {state.high_score:05d}", 1012, 22, (255, 255, 255), self.hud_font)

    def _game_over_overlay(self, state: GameState) -> None:
        panel = self._modal_panel((280, 166, 720, 394), self.config.danger_color)
        self._badge("Kết thúc", panel.centerx, panel.top + 48, self.config.danger_color)
        self._text("Endless Run", self.title_font, self.config.text_color, (panel.centerx, panel.top + 130), center=True)
        self._text("Điểm", self.small_font, (85, 96, 112), (panel.centerx - 160, panel.top + 210), center=True)
        self._text(str(state.score), self.ui_font, self.config.text_color, (panel.centerx - 160, panel.top + 254), center=True)
        self._text("Kỷ lục", self.small_font, (85, 96, 112), (panel.centerx + 160, panel.top + 210), center=True)
        self._text(str(state.high_score), self.ui_font, self.config.text_color, (panel.centerx + 160, panel.top + 254), center=True)
        self._key_hint("R", "Chơi lại", pygame.Rect(panel.centerx - 126, panel.top + 308, 252, 64))

    def _pause_overlay(self, state: GameState) -> None:
        panel = self._modal_panel((280, 166, 720, 394), self.config.accent_color)
        self._badge("Tạm dừng", panel.centerx, panel.top + 48, self.config.accent_color)
        self._text("Endless Run", self.title_font, self.config.text_color, (panel.centerx, panel.top + 130), center=True)
        self._text(f"Điểm hiện tại: {state.score}", self.ui_font, self.config.text_color, (panel.centerx, panel.top + 214), center=True)
        self._key_row(("ESC", "Tiếp tục"), ("R", "Chơi lại"), panel, y_offset=302)

    def _confirm_quit_overlay(self, state: GameState) -> None:
        panel = self._modal_panel((280, 166, 720, 394), (94, 145, 255))
        self._badge("Xác nhận", panel.centerx, panel.top + 48, (94, 145, 255))
        self._text("Bạn muốn thoát game?", self.ui_font, self.config.text_color, (panel.centerx, panel.top + 138), center=True)
        self._text(f"Điểm hiện tại: {state.score}", self.small_font, self.config.text_color, (panel.centerx, panel.top + 214), center=True)
        self._key_row(("Enter", "Thoát"), ("ESC", "Ở lại"), panel, y_offset=302)

    def _modal_panel(self, rect: tuple[int, int, int, int], accent: tuple[int, int, int]) -> pygame.Rect:
        shade = pygame.Surface((self.config.width, self.config.height), pygame.SRCALPHA)
        shade.fill((18, 25, 37, 145))
        self.canvas.blit(shade, (0, 0))
        panel = pygame.Rect(rect)
        pygame.draw.rect(self.canvas, (0, 0, 0, 48), panel.move(0, 8), border_radius=34)
        pygame.draw.rect(self.canvas, (255, 255, 255), panel, border_radius=34)
        pygame.draw.rect(self.canvas, (255, 243, 216), panel.inflate(-14, -14), 3, border_radius=28)
        pygame.draw.rect(self.canvas, accent, panel, 5, border_radius=34)
        return panel

    def _badge(self, text: str, x: int, y: int, color: tuple[int, int, int]) -> None:
        surface = self.small_font.render(text, True, self.config.text_color)
        bg = surface.get_rect(center=(x, y)).inflate(34, 14)
        pygame.draw.rect(self.canvas, color, bg, border_radius=16)
        self.canvas.blit(surface, surface.get_rect(center=bg.center))

    def _key_row(self, left: tuple[str, str], right: tuple[str, str], panel: pygame.Rect, y_offset: int) -> None:
        gap = 38
        width = 252
        height = 64
        x = panel.centerx - width - gap // 2
        y = panel.top + y_offset - height // 2
        self._key_hint(left[0], left[1], pygame.Rect(x, y, width, height))
        self._key_hint(right[0], right[1], pygame.Rect(x + width + gap, y, width, height))

    def _key_hint(self, key: str, label: str, rect: pygame.Rect) -> None:
        pygame.draw.rect(self.canvas, (245, 248, 252), rect, border_radius=14)
        pygame.draw.rect(self.canvas, (218, 226, 236), rect, 2, border_radius=14)
        key_surface = self.small_font.render(key, True, (255, 255, 255))
        label_surface = self.small_font.render(label, True, self.config.text_color)
        key_rect = pygame.Rect(rect.left + 14, rect.centery - 21, min(104, max(56, key_surface.get_width() + 24)), 42)
        pygame.draw.rect(self.canvas, self.config.text_color, key_rect, border_radius=9)
        self.canvas.blit(key_surface, key_surface.get_rect(center=key_rect.center))
        self.canvas.blit(label_surface, label_surface.get_rect(midleft=(key_rect.right + 8, rect.centery)))

    def _pill(
        self,
        text: str,
        x: int,
        y: int,
        color: tuple[int, int, int],
        font: pygame.font.Font,
    ) -> None:
        surface = font.render(text, True, self.config.text_color)
        bg = pygame.Rect(x, y, surface.get_width() + 16, surface.get_height() + 8)
        pygame.draw.rect(self.canvas, (0, 0, 0, 30), bg.move(0, 2), border_radius=12)
        pygame.draw.rect(self.canvas, color, bg, border_radius=12)
        self.canvas.blit(surface, (x + 8, y + 4))

    def _shadow(self, x: int, y: int, radius: int) -> None:
        surf = pygame.Surface((radius * 2, 18), pygame.SRCALPHA)
        pygame.draw.ellipse(surf, (38, 55, 44, 70), (0, 0, radius * 2, 18))
        self.canvas.blit(surf, (x - radius, y))

    def _text(
        self,
        text: str,
        font: pygame.font.Font,
        color: tuple[int, int, int],
        pos: tuple[int, int],
        center: bool = False,
    ) -> None:
        surface = font.render(text, True, color)
        rect = surface.get_rect(center=pos) if center else surface.get_rect(topleft=pos)
        self.canvas.blit(surface, rect)

    def _present(self) -> None:
        window_w, window_h = self.screen.get_size()
        scale = min(window_w / self.config.width, window_h / self.config.height)
        scaled_size = (int(self.config.width * scale), int(self.config.height * scale))
        x = (window_w - scaled_size[0]) // 2
        y = (window_h - scaled_size[1]) // 2
        backdrop = pygame.transform.smoothscale(self.backdrop, (window_w, window_h))
        self.screen.blit(backdrop, (0, 0))
        if self.overlay_active:
            shade = pygame.Surface((window_w, window_h), pygame.SRCALPHA)
            shade.fill((18, 25, 37, 145))
            self.screen.blit(shade, (0, 0))
        scaled = pygame.transform.scale(self.canvas, scaled_size)
        self.screen.blit(scaled, (x, y))
