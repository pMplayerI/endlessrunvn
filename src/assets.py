from pathlib import Path
import sys

import pygame


ROOT = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parents[1]))
ASSETS = ROOT / "assets"


def asset_path(*parts: str) -> Path:
    return ASSETS.joinpath(*parts)


def load_image(*parts: str, scale: float = 1.0, smooth: bool = True) -> pygame.Surface:
    image = pygame.image.load(str(asset_path(*parts))).convert_alpha()
    if scale != 1.0:
        size = image.get_size()
        scaled_size = (int(size[0] * scale), int(size[1] * scale))
        transform = pygame.transform.smoothscale if smooth else pygame.transform.scale
        image = transform(image, scaled_size)
    return image


def load_font(size: int) -> pygame.font.Font:
    fonts = ("segoeui", "arial", "tahoma", "dejavusans")
    return pygame.font.SysFont(fonts, size)
