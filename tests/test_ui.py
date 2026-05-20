import pygame

from src.ui import (
    wants_cancel_quit,
    wants_confirm_quit,
    wants_escape,
    wants_jump,
    wants_restart,
)


def keydown(key: int) -> pygame.event.Event:
    return pygame.event.Event(pygame.KEYDOWN, key=key)


def keyup(key: int) -> pygame.event.Event:
    return pygame.event.Event(pygame.KEYUP, key=key)


def test_jump_keys() -> None:
    assert wants_jump(keydown(pygame.K_SPACE))
    assert wants_jump(keydown(pygame.K_UP))
    assert not wants_jump(keydown(pygame.K_w))
    assert not wants_jump(keydown(pygame.K_LEFT))


def test_restart_keys() -> None:
    assert wants_restart(keydown(pygame.K_r))
    assert not wants_restart(keydown(pygame.K_RETURN))


def test_pause_and_quit_keys() -> None:
    assert wants_escape(keydown(pygame.K_ESCAPE))
    assert wants_confirm_quit(keydown(pygame.K_RETURN))
    assert not wants_confirm_quit(keydown(pygame.K_y))
    assert wants_cancel_quit(keydown(pygame.K_ESCAPE))
    assert not wants_cancel_quit(keydown(pygame.K_n))
