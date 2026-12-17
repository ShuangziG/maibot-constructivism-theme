"""主题内嵌字体：随插件离线分发，不向任何 CDN 取字。

两款字体，各管一段：
  * Sofia Sans Extra Condensed —— 拉丁 + 西里尔子集，保留可变字重轴（wght 1–1000）
    与 tnum 等宽数字特性。给数字、编号、西文眉标、俄文海报字与品牌牌。
  * CV Hei SC —— 思源黑体（Noto Sans SC）wght=900 的子集，自带拉丁，
    所以中英混排的标题是同一套字形。给中文大标题与分区标题。
    按 unicode-range 切成 7 片（Google Fonts 的按字符子集接口单次只肯给 600 字符），
    浏览器按字符自己挑片；分片清单在 theme/fonts/cv-hei-ranges.json。

授权与合规：
  * 两款都是 SIL OFL 1.1，授权正文在 theme/fonts/OFL-*.txt。
  * Sofia Sans 的 OFL 未声明保留字体名，子集化后沿用原名。
  * 思源黑体的 OFL 声明了保留字体名 "Source"，子集化属于"修改版本"，
    因此家族名改成 CV Hei SC（name 表已改写），版权与授权字段原样保留。
    重新生成子集请用 temp/probes/cv-fetch-hei.py，不要手工改字体文件。

CSS 只声明字体资源，不决定哪里使用；字族分配在 et_variants 与 theme/parts。
"""

from __future__ import annotations

import base64
import json
from functools import lru_cache
from pathlib import Path

FONT_DIR = Path(__file__).parent / "theme" / "fonts"

# (CSS family, 文件, font-weight 描述符)。
# Sofia Sans 是可变字重原件，主题只用 600–800，声明 400–900 的可用区间。
FONT_FACES: tuple[tuple[str, str, str], ...] = (
    ("Sofia Sans Extra Condensed", "sofia-sans-extra-condensed-latin-cyrillic-variable.woff2", "400 900"),
)

# 中文展示体：同一家族的多片，每片带自己的 unicode-range。
HEI_FAMILY = "CV Hei SC"
HEI_WEIGHT = "900"
HEI_MANIFEST = "cv-hei-ranges.json"


def _face(family: str, payload: str, weight: str, unicode_range: str = "") -> str:
    extra = f"unicode-range:{unicode_range};" if unicode_range else ""
    return (
        f"@font-face{{font-family:'{family}';font-style:normal;font-weight:{weight};"
        f"font-display:swap;{extra}"
        f"src:url(data:font/woff2;base64,{payload}) format('woff2');}}"
    )


def _encode(path: Path) -> str:
    if not path.is_file():
        raise FileNotFoundError(f"constructivist-theme: 缺少内嵌字体 {path}")
    return base64.b64encode(path.read_bytes()).decode("ascii")


@lru_cache(maxsize=1)
def load_font_css() -> str:
    """把全部 WOFF2 编成 data URI @font-face；只读本插件自己的资源。"""
    rules: list[str] = []
    for family, filename, weight in FONT_FACES:
        rules.append(_face(family, _encode(FONT_DIR / filename), weight))

    manifest_path = FONT_DIR / HEI_MANIFEST
    if not manifest_path.is_file():
        raise FileNotFoundError(f"constructivist-theme: 缺少分片清单 {manifest_path}")
    shards = json.loads(manifest_path.read_text(encoding="utf-8"))
    for shard in shards:
        rules.append(
            _face(HEI_FAMILY, _encode(FONT_DIR / shard["file"]), HEI_WEIGHT, shard["range"])
        )
    return "\n".join(rules) + "\n"
