"""主题内嵌字体：随插件离线分发，不向任何 CDN 取字。

原件与转换后的 WOFF2 独立存放；授权见 theme/fonts/OFL-*.txt。
CSS 只声明字体资源，不决定哪里使用；字族分配在 et_variants 与 theme/parts。
"""

from __future__ import annotations

import base64
from functools import lru_cache
from pathlib import Path

FONT_DIR = Path(__file__).parent / "theme" / "fonts"

# (CSS family, 文件, font-weight 描述符)。Oswald 是可调字重原件，只取 500–700 的标题/标注区间。
FONT_FACES: tuple[tuple[str, str, str], ...] = (
    ("Russo One", "russo-one-latin-cyrillic.woff2", "400"),
    ("Oswald", "oswald-latin-cyrillic-variable.woff2", "500 700"),
    ("ZCOOL QingKe HuangYou", "zcool-qingke-huangyou-regular.woff2", "400"),
)


@lru_cache(maxsize=1)
def load_font_css() -> str:
    """把三份 WOFF2 编成 data URI @font-face；只读本插件自己的资源。"""
    rules: list[str] = []
    for family, filename, weight in FONT_FACES:
        path = FONT_DIR / filename
        if not path.is_file():
            raise FileNotFoundError(f"constructivist-theme: 缺少内嵌字体 {path}")
        payload = base64.b64encode(path.read_bytes()).decode("ascii")
        rules.append(
            f"@font-face{{font-family:'{family}';font-style:normal;font-weight:{weight};"
            f"font-display:swap;src:url(data:font/woff2;base64,{payload}) format('woff2');}}"
        )
    return "\n".join(rules) + "\n"
