"""Give static JS/CSS content hashes so browsers refresh changed resources."""
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]


def main():
    from build_fx_bootstrap import build
    build()
    from build_stocks_bootstrap import build as build_stocks
    build_stocks()
    path = ROOT / 'site/index.html'
    original = text = path.read_text()
    for name in ('app.js', 'routing.js', 'fx.js', 'stocks.js', 'tools.js', 'rank.js', 'radar.js', 'style.css'):
        digest = hashlib.sha256((ROOT / 'site' / name).read_bytes()).hexdigest()[:12]
        pattern = r'(?P<attr>(?:src|href)=["\'])\./' + re.escape(name) + r'(?:\?v=[0-9a-f]+)?(?P<end>["\'])'
        text, count = re.subn(pattern, lambda match: match['attr'] + './' + name + '?v=' + digest + match['end'], text)
        if count != 1:
            raise ValueError('Expected one asset reference: ' + name)
    if text != original:
        path.write_text(text)
    # Real static entrypoints let clean URLs survive refresh on GitHub Pages and
    # the existing custom-domain proxy. The proxy supplies its own root base.
    shell = text.replace('<head>', '<head><script>if(!document.querySelector("base")){const base=document.createElement("base");base.href="../";document.head.append(base);}</script>', 1)
    for name in ('news','fx','stocks','tools','daily','hot','x','rank','radar','sources','saved','about','article'):
        target=ROOT/'site'/name/'index.html'
        target.parent.mkdir(parents=True,exist_ok=True)
        page = shell
        if name == 'rank':
            page = re.sub(r'<title>.*?</title>', '<title>中文 X 涨粉榜 · 知新</title>', page)
            page = re.sub(r'<meta name="description" content="[^"]*">',
                          '<meta name="description" content="中文 X 创作者近 7 天涨粉榜，按粉丝量分档，查看净增、涨幅与粉丝趋势。">', page)
        if name == 'radar':
            snapshot = json.loads((ROOT / 'site/data/radar.json').read_text(encoding='utf-8'))
            payload = json.dumps(snapshot, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
            page = re.sub(r'<title>.*?</title>', '<title>企业 AI 雷达 · 知新</title>', page)
            page = re.sub(r'<meta name="description" content="[^"]*">',
                          '<meta name="description" content="关注 FDE 与企业 AI 落地话题，查看热度、证据帖和选题角度。">', page)
            page = page.replace('</head>', f'<script type="application/json" id="snapshot">{payload}</script>\n</head>', 1)
        if not target.exists() or target.read_text() != page:
            target.write_text(page)


if __name__ == '__main__':
    main()
