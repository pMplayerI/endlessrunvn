# Endless Run

Game chạy vô tận kiểu Chrome Dino, viết bằng Python/Pygame.

## Yêu cầu

- Python 3.13+ hoặc bản Python 3 tương thích Pygame.
- Windows PowerShell.
- Không cần cài package global; dùng `.venv` trong project.

## Cài đặt

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Chạy test

```powershell
.venv\Scripts\python.exe -m pytest
```

## Chạy game

```powershell
.venv\Scripts\python.exe -m src.main
```

## Hướng dẫn chơi

- Mục tiêu: chạy càng lâu càng tốt để ghi điểm cao.
- `Space`, `↑`: nhảy qua vật cản.
- `R`: tạm dừng khi đang chạy, chơi lại khi tạm dừng hoặc kết thúc.
- `ESC`: tạm dừng khi đang chạy, tiếp tục khi đang tạm dừng.
- Thua khi nhân vật va chạm với ốc sên hoặc chim bay.
- Không có màn thắng; game tăng tốc dần theo thời gian.

## Cấu trúc file

```text
endlessrun/
  assets/
    background/
    fly/
    player/
    snail/
  src/
    __init__.py
    main.py
    config.py
    assets.py
    game.py
    renderer.py
    ui.py
  tests/
    test_game.py
    test_ui.py
  README.md
  requirements.txt
  pyproject.toml
  .gitignore
```

## Giải thích ngắn gọn từng file/folder

- `assets/`: chứa hình nền, mặt đất, nhân vật, ốc sên, chim bay.
- `src/__init__.py`: đánh dấu `src` là Python package.
- `src/main.py`: entry point, tạo cửa sổ và chạy game loop.
- `src/config.py`: cấu hình kích thước, tốc độ, trọng lực, màu UI.
- `src/assets.py`: helper load asset theo đường dẫn project/package.
- `src/game.py`: logic gameplay, va chạm, điểm, spawn vật cản.
- `src/renderer.py`: vẽ background, nhân vật, vật cản, HUD, overlay.
- `src/ui.py`: xử lý phím nhảy, tạm dừng, chơi lại, xác nhận thoát.
- `tests/`: test logic game và input UI.
- `requirements.txt`: dependency cần cài trong `.venv`.
- `pyproject.toml`: cấu hình pytest.
- `.gitignore`: bỏ qua venv, cache, build output.
