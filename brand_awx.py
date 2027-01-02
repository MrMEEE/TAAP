#!/usr/bin/env python3
"""Install the TAAP version API into a disposable AWX source checkout."""

import sys
from pathlib import Path


def brand_awx(checkout: Path, resources: Path) -> None:
    urls = checkout / 'awx' / 'api' / 'urls' / 'urls.py'
    view = checkout / 'awx' / 'api' / 'views' / 'taap_versions.py'
    if not urls.is_file() or not view.parent.is_dir():
        raise RuntimeError('Unsupported AWX layout: API URLs or views are missing')
    source = urls.read_text()
    import_line = 'from awx.api.views.taap_versions import TaapVersionsView\n'
    anchor = 'v2_urls = [\n'
    route = "    re_path(r'^taap_versions/$', TaapVersionsView.as_view(), name='taap_versions'),\n"
    if source.count(anchor) != 1 or source.count(import_line) > 1 or source.count(route) > 1:
        raise RuntimeError('Unsupported AWX API URL layout')
    if import_line not in source:
        source = source.replace(anchor, import_line + '\n' + anchor)
    if route not in source:
        source = source.replace(anchor, anchor + route)
    view.write_text((resources / 'taap_versions.py').read_text())
    urls.write_text(source)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Usage: python3 brand_awx.py /path/to/awx')
    brand_awx(Path(sys.argv[1]).resolve(), Path(__file__).resolve().parent)
