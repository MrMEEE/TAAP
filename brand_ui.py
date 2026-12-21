#!/usr/bin/env python3
"""Apply TAAP branding to a disposable ansible-ui checkout before compilation."""

import base64
import json
import re
import struct
import sys
from pathlib import Path


def brand_ui(checkout: Path, resources: Path) -> None:
    assets = checkout / 'frontend' / 'assets'
    for name in ('awx-logo.svg', 'awx-icon.svg'):
        if not (assets / name).is_file():
            raise RuntimeError(f'Unsupported ansible-ui layout: missing {assets / name}')
    login = checkout / 'frontend' / 'awx' / 'main' / 'AwxLogin.tsx'
    if not login.is_file():
        raise RuntimeError(f'Unsupported ansible-ui layout: missing {login}')
    masthead = login.with_name('AwxMasthead.tsx')
    if not masthead.is_file():
        raise RuntimeError(f'Unsupported ansible-ui layout: missing {masthead}')
    original_brand = '<AwxBrand style={{ height: 60 }} />'
    image_brand = ('<img src="/assets/awx-logo.svg" alt="TAAP" '
                   'style={{ height: 60, width: \'auto\' }} />')
    masthead_content = masthead.read_text()
    if original_brand not in masthead_content and image_brand not in masthead_content:
        raise RuntimeError('Unsupported ansible-ui masthead brand component')
    role_filter_files = (
        'administration/management-jobs/ManagementJobPage/ManagementJobPage.tsx',
        'resources/templates/TemplatePage/TemplatePage.tsx',
        'resources/templates/WorkflowJobTemplatePage/WorkflowJobTemplatePage.tsx',
        'resources/projects/ProjectPage/ProjectPage.tsx',
    )
    role_filter_changes = []
    for name in role_filter_files:
        path = checkout / 'frontend' / 'awx' / name
        if not path.is_file():
            raise RuntimeError(f'Unsupported ansible-ui layout: missing {path}')
        content = path.read_text()
        if content.count('notification_admin_role') + content.count('add_notificationtemplate') != 1:
            raise RuntimeError(f'Unsupported notification permission filter in {path}')
        role_filter_changes.append((path, content.replace('notification_admin_role', 'add_notificationtemplate')))
    css = (resources / 'login-branding.css').read_text()
    image = (resources / 'logo-transparent-outline.png').read_bytes()
    if image[:8] != b'\x89PNG\r\n\x1a\n':
        raise ValueError('TAAP logo must be a PNG')
    width, height = struct.unpack('>II', image[16:24])
    encoded = base64.b64encode(image).decode('ascii')
    # Redundant root dimensions let SVGO remove viewBox, breaking masthead scaling.
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" '
           f'viewBox="0 0 {width} {height}"><title>TAAP</title>'
           f'<image width="{width}" height="{height}" href="data:image/png;base64,{encoded}"/>'
           '</svg>\n')
    for name in ('awx-logo.svg', 'awx-icon.svg'):
        (assets / name).write_text(svg)

    translations = sorted((checkout / 'locales').glob('*/translation.json'))
    if not translations:
        raise RuntimeError('Unsupported ansible-ui layout: no translations found')
    product = re.compile(r'(?<![\w/.:@-])AWX(?![\w/.-])')

    def translate(value):
        if isinstance(value, str):
            return product.sub('TAAP', value)
        if isinstance(value, dict):
            return {key: 'TAAP' if key == 'AWX' else translate(text) for key, text in value.items()}
        if isinstance(value, list):
            return [translate(text) for text in value]
        return value

    for path in translations:
        path.write_text(json.dumps(translate(json.loads(path.read_text())),
                                   ensure_ascii=False, indent=2) + '\n')
    stylesheet = 'taap-login-branding.css'
    css_import = f"import './{stylesheet}';\n"
    content = login.read_text()
    if css_import not in content:
        login.write_text(css_import + content)
    (login.parent / stylesheet).write_text(css)
    masthead.write_text(masthead_content.replace(original_brand, image_brand).replace(
        "import AwxBrand from '../../assets/awx-logo.svg';\n", ''))
    for path, content in role_filter_changes:
        path.write_text(content)
    print('TAAP logo, favicon and display translations applied; build with PRODUCT=TAAP')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Usage: python3 brand_ui.py /path/to/ansible-ui')
    brand_ui(Path(sys.argv[1]).resolve(), Path(__file__).resolve().parent)
