import os
import random

COLS = 52
ROWS = 7
CELL = 12
GAP = 3
STEP = CELL + GAP
PAD = 10

FONT = {
    "Y": [
        "10001",
        "01010",
        "00100",
        "00100",
        "00100",
    ],
    "U": [
        "10001",
        "10001",
        "10001",
        "10001",
        "01110",
    ],
    "K": [
        "10001",
        "10010",
        "11100",
        "10010",
        "10001",
    ],
    "E": [
        "11111",
        "10000",
        "11110",
        "10000",
        "11111",
    ],
}

THEMES = {
    "dark": {
        "empty": "#161b22",
        "greens": ["#0e4429", "#006d32", "#26a641", "#39d353"],
        "snake_head": "#a855f7",
        "snake_body": "#9333ea",
    },
    "light": {
        "empty": "#ebedf0",
        "greens": ["#9be9a8", "#40c463", "#30a14e", "#216e39"],
        "snake_head": "#7e22ce",
        "snake_body": "#9333ea",
    },
}


def build_grid():
    grid = [[0 for _ in range(COLS)] for _ in range(ROWS)]
    word = "YUKEE"
    start_col = 10
    start_row = 1

    col_cursor = start_col
    for ch in word:
        pattern = FONT[ch]
        for r_idx, row_str in enumerate(pattern):
            for c_idx, val in enumerate(row_str):
                if val == "1":
                    grid[start_row + r_idx][col_cursor + c_idx] = random.randint(1, 4)
        col_cursor += 7
    return grid


def generate_path(targets):
    remaining = targets[:]
    random.shuffle(remaining)
    curr = (0, 0)
    path = [curr]

    while remaining:
        nxt = remaining.pop(0)
        r, c = curr
        tr, tc = nxt
        while c != tc:
            c += 1 if tc > c else -1
            path.append((r, c))
        while r != tr:
            r += 1 if tr > r else -1
            path.append((r, c))
        curr = nxt
    return path


def render_svg(grid, path, theme_name):
    theme = THEMES[theme_name]
    width = PAD * 2 + COLS * STEP - GAP
    height = PAD * 2 + ROWS * STEP - GAP
    duration = max(12, len(path) * 0.08)

    eaten_at = {}
    for idx, pos in enumerate(path):
        if pos not in eaten_at:
            eaten_at[pos] = idx / len(path)

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}">',
        "<style>",
    ]

    for r in range(ROWS):
        for c in range(COLS):
            if grid[r][c] > 0 and (r, c) in eaten_at:
                pct = eaten_at[(r, c)] * 100
                p1 = max(0.0, pct - 0.1)
                p2 = min(100.0, pct + 0.1)
                color = theme["greens"][grid[r][c] - 1]
                lines.append(
                    f"@keyframes c_{r}_{c} {{ 0%, {p1:.2f}% {{ fill: {color}; }} {p2:.2f}%, 100% {{ fill: {theme['empty']}; }} }}"
                )
                lines.append(f".c_{r}_{c} {{ animation: c_{r}_{c} {duration:.1f}s linear infinite; }}")

    snake_len = 5
    for s in range(snake_len):
        kf = []
        for idx, (r, c) in enumerate(path):
            pos_idx = max(0, idx - s)
            sr, sc = path[pos_idx]
            x = PAD + sc * STEP
            y = PAD + sr * STEP
            pct = (idx / len(path)) * 100
            kf.append(f"{pct:.2f}% {{ transform: translate({x}px, {y}px); }}")
        lines.append(f"@keyframes s_{s} {{ {' '.join(kf)} }}")
        lines.append(f".s_{s} {{ animation: s_{s} {duration:.1f}s linear infinite; }}")

    lines.append("</style>")

    for r in range(ROWS):
        for c in range(COLS):
            x = PAD + c * STEP
            y = PAD + r * STEP
            cls = f' class="c_{r}_{c}"' if grid[r][c] > 0 and (r, c) in eaten_at else ""
            fill = theme["greens"][grid[r][c] - 1] if grid[r][c] > 0 else theme["empty"]
            lines.append(f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="2" fill="{fill}"{cls} />')

    for s in range(snake_len - 1, -1, -1):
        fill = theme["snake_head"] if s == 0 else theme["snake_body"]
        opacity = 1.0 - (s * 0.12)
        lines.append(
            f'<rect class="s_{s}" width="{CELL}" height="{CELL}" rx="3" fill="{fill}" opacity="{opacity:.2f}" />'
        )

    lines.append("</svg>")
    return "\n".join(lines)


def main():
    os.makedirs("dist", exist_ok=True)
    grid = build_grid()
    targets = [(r, c) for r in range(ROWS) for c in range(COLS) if grid[r][c] > 0]
    path = generate_path(targets)

    with open("dist/github-contribution-grid-snake.svg", "w", encoding="utf-8") as f:
        f.write(render_svg(grid, path, "light"))

    with open("dist/github-contribution-grid-snake-dark.svg", "w", encoding="utf-8") as f:
        f.write(render_svg(grid, path, "dark"))


if __name__ == "__main__":
    main()
