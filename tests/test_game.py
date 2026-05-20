from src.config import Config
from src.game import GameState, rects_overlap


def make_state() -> GameState:
    return GameState(Config(), (80, 96), (70, 44), (72, 44))


def test_rects_overlap_detects_collision() -> None:
    assert rects_overlap((0, 0, 10, 10), (5, 5, 10, 10))
    assert not rects_overlap((0, 0, 10, 10), (11, 11, 10, 10))


def test_jump_only_when_grounded() -> None:
    state = make_state()
    state.jump()
    first_velocity = state.player.velocity_y
    state.jump()
    assert first_velocity == state.config.jump_velocity
    assert state.player.velocity_y == first_velocity
    assert not state.player.on_ground


def test_score_and_speed_increase() -> None:
    state = make_state()
    state.update(1.0)
    assert state.score == 10
    assert state.speed > state.config.base_speed


def test_reset_preserves_high_score() -> None:
    state = make_state()
    state.score = 42
    state.high_score = 42
    state.reset()
    assert state.score == 0
    assert state.high_score == 42
    assert state.running
