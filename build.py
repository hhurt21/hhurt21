"""GitHub プロフィールの絵（assets/*.svg）と README.md を作る。

使い方: python build.py
数字は、ログインなしで見える公開情報だけから取る（非公開リポジトリは数えない）。
"""

import html
import json
import urllib.request
from collections import defaultdict
from datetime import date
from pathlib import Path

USER = "hhurt21"
HERE = Path(__file__).parent
OUT = HERE / "assets"
W = 860
FONT = "'Yu Gothic UI','Hiragino Sans','Noto Sans JP','Noto Sans CJK JP',system-ui,sans-serif"

THEMES = {
    "light": dict(bg="#f4f6fb", panel="#ffffff", line="#d5dae6", ink="#171b26",
                  sub="#4d566b", accent="#3d4fd1", soft="#dfe3fa"),
    "dark": dict(bg="#131722", panel="#1c2130", line="#323a4e", ink="#f0f2f8",
                 sub="#a9b2c6", accent="#8e9bff", soft="#2a3157"),
}

APPS = [
    dict(repo="dmm-browse-game", file="launcher", name="ブラゲランチャー", icon="pad",
         text=["ブラウザゲームと PC ゲームを、", "ひとつの画面から起動"]),
    dict(repo="voxdrop", file="voxdrop", name="VoxDrop", icon="voice",
         text=["声だけで Discord のメッセージを", "入力・送信・宛先の切り替え"]),
    dict(repo="usb-preview", file="usb", name="USB 見張り", icon="usb",
         text=["USB が「外れる音」の原因を探す。", "つないだ・外れたをその場で表示"]),
    dict(repo="project-delete-", file="cleaner", name="Rust 容量そうじ", icon="blocks",
         text=["ビルドでたまる作業フォルダを", "見つけて、容量を減らす"]),
]


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "profile-build"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8")


def languages():
    total = defaultdict(int)
    for app in APPS:
        for k, v in json.loads(get(f"https://api.github.com/repos/{USER}/{app['repo']}/languages")).items():
            total[k] += v
    whole = sum(total.values())
    return [(k, v / whole * 100) for k, v in sorted(total.items(), key=lambda x: -x[1])[:5]]


def text(x, y, s, size, color, weight=400, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
            f'fill="{color}" text-anchor="{anchor}">{html.escape(s)}</text>')


def svg(h, title, body, t):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" '
            f'role="img" font-family="{FONT}"><title>{html.escape(title)}</title>'
            f'<rect width="{W}" height="{h}" rx="20" fill="{t["bg"]}"/>{"".join(body)}</svg>\n')


def icon(kind, x, y, t):
    """96×96 の絵。"""
    a, s = t["accent"], t["panel"]
    line = f'fill="none" stroke="{a}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"'
    if kind == "pad":
        d = (f'<rect x="8" y="26" width="80" height="46" rx="23" {line}/>'
             f'<path d="M32 39v20M22 49h20" {line}/><circle cx="62" cy="55" r="5" fill="{a}"/>'
             f'<circle cx="72" cy="43" r="5" fill="{a}"/>')
    elif kind == "voice":
        d = f'<path d="M14 40v16M31 26v44M48 12v72M65 28v40M82 40v16" {line}/>'
    elif kind == "usb":
        d = (f'<rect x="28" y="38" width="40" height="46" rx="8" {line}/>'
             f'<rect x="35" y="12" width="26" height="26" rx="3" {line}/>'
             f'<path d="M44 22v5M52 22v5" {line}/>')
    else:
        d = (f'<rect x="10" y="56" width="32" height="28" rx="5" fill="{a}"/>'
             f'<rect x="50" y="56" width="32" height="28" rx="5" fill="{a}"/>'
             f'<rect x="30" y="20" width="32" height="28" rx="5" fill="{s}" stroke="{a}" '
             f'stroke-width="4" stroke-dasharray="7 6"/>')
    return f'<g transform="translate({x} {y})">{d}</g>'


def window(x, y, w, h, kind, t):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{t["panel"]}" '
            f'stroke="{t["line"]}" stroke-width="2"/>'
            f'<path d="M{x} {y + 30}h{w}" stroke="{t["line"]}" stroke-width="2"/>'
            f'<rect x="{x + 14}" y="{y + 11}" width="44" height="8" rx="4" fill="{t["soft"]}"/>'
            + icon(kind, x + (w - 96) // 2, y + 30 + (h - 30 - 96) // 2, t))


def hero(t):
    b = [text(48, 130, USER, 76, t["ink"], 700),
         text(50, 190, "Windows 用の道具を", 32, t["ink"], 600),
         text(50, 234, "Rust で作っています", 32, t["ink"], 600),
         text(50, 290, "ゲーム・音声入力・パソコンの手入れ", 24, t["sub"])]
    b += [window(x, y, 160, 142, k, t) for x, y, k in
          [(480, 28, "pad"), (654, 28, "voice"), (480, 184, "usb"), (654, 184, "blocks")]]
    return svg(354, f"{USER}：Windows 用の道具を Rust で作っています", b, t)


def tile(app, t):
    b = [f'<rect x="28" y="28" width="136" height="136" rx="20" fill="{t["panel"]}" '
         f'stroke="{t["line"]}" stroke-width="2"/>', icon(app["icon"], 48, 48, t),
         text(196, 68, app["name"], 34, t["ink"], 700)]
    b += [text(196, 112 + i * 36, s, 25, t["sub"]) for i, s in enumerate(app["text"])]
    b.append(text(828, 66, "見る →", 24, t["accent"], 600, "end"))
    return svg(192, f'{app["name"]}：{"".join(app["text"])}', b, t)


def stats(langs, t):
    b = [text(40, 62, "使っている言語", 30, t["ink"], 700),
         text(820, 62, f"公開アプリ{len(APPS)}本のコード量", 22, t["sub"], 400, "end")]
    for i, (name, pct) in enumerate(langs):
        y = 116 + i * 46
        b.append(text(40, y, name, 25, t["ink"]))
        b.append(f'<rect x="230" y="{y - 17}" width="{max(3, pct / langs[0][1] * 470):.1f}" height="16" '
                 f'rx="4" fill="{t["accent"]}"/>')
        b.append(text(820, y, f"{pct:.1f}%", 25, t["ink"], 400, "end"))
    d = date.today()
    b.append(text(820, 356, f"{d.year}年{d.month}月{d.day}日 時点", 20, t["sub"], 400, "end"))
    return svg(382, "使っている言語：" + "、".join(f"{n} {p:.1f}%" for n, p in langs), b, t)


def picture(name, alt, link=None):
    p = (f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/{name}-dark.svg">'
         f'<img src="assets/{name}-light.svg" width="100%" alt="{html.escape(alt)}"></picture>')
    return f'<a href="{link}">{p}</a>' if link else p


def main():
    OUT.mkdir(exist_ok=True)
    langs = languages()
    for mode, t in THEMES.items():
        made = {"hero": hero(t), "languages": stats(langs, t)}
        made |= {f'app-{a["file"]}': tile(a, t) for a in APPS}
        for name, body in made.items():
            (OUT / f"{name}-{mode}.svg").write_text(body, encoding="utf-8", newline="\n")
    parts = [picture("hero", f"{USER}。Windows 用の道具を Rust で作っています"), "## 作ったもの"]
    parts += [picture(f'app-{a["file"]}', f'{a["name"]}：{"".join(a["text"])}',
                      f'https://github.com/{USER}/{a["repo"]}') for a in APPS]
    links = "・".join(f'[{a["name"]}](https://github.com/{USER}/{a["repo"]}/releases/latest)' for a in APPS)
    parts += [f"ダウンロード：{links}", "## 言語",
              picture("languages", "使っている言語：" + "、".join(f"{n} {p:.1f}%" for n, p in langs))]
    (HERE / "README.md").write_text("\n\n".join(parts) + "\n", encoding="utf-8", newline="\n")
    print(langs)


if __name__ == "__main__":
    main()
