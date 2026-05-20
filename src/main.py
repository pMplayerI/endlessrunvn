from __future__ import annotations

import pygame

from src.config import Config
from src.game import GameState
from src.renderer import Renderer
from src.ui import (
    wants_cancel_quit,
    wants_confirm_quit,
    wants_escape,
    wants_jump,
    wants_restart,
)


def main() -> None:
    pygame.init()
    config = Config()
    info = pygame.display.Info()
    window_size = (
        max(config.width, info.current_w - 80),
        max(config.height, info.current_h - 120),
    )
    screen = pygame.display.set_mode(window_size, pygame.RESIZABLE)
    pygame.display.set_caption(config.title)
    clock = pygame.time.Clock()
    renderer = Renderer(screen, config)
    state = GameState(config, renderer.player_size, renderer.snail_size, renderer.fly_size)

    playing = True
    while playing:
        dt = clock.tick(config.fps) / 1000
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                state.ask_quit()
            elif event.type == pygame.VIDEORESIZE:
                screen = pygame.display.get_surface() or screen
                renderer.set_screen(screen)
            elif state.quit_confirm:
                if wants_confirm_quit(event):
                    playing = False
                elif wants_cancel_quit(event):
                    state.quit_confirm = False
                    state.paused = True
            elif wants_escape(event):
                if state.paused:
                    state.resume()
                elif not state.game_over:
                    state.pause()
            elif wants_restart(event):
                if state.game_over or state.paused:
                    state.reset()
                else:
                    state.pause()
            elif wants_jump(event):
                if not state.game_over:
                    state.jump()

        state.update(dt)
        renderer.draw(state)
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
