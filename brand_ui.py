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
    about = checkout / 'frontend' / 'common' / 'AboutModal.tsx'
    if not about.is_file():
        raise RuntimeError(f'Unsupported ansible-ui layout: missing {about}')
    about_content = about.read_text()
    about_import = "import { useTaapVersions } from './taapVersions';\n"
    hook_anchor = '  const { t } = useTranslation();\n'
    hook = '  const { versions, error } = useTaapVersions();\n'
    layouts = {
        tag: (f'          <{tag} component="dt">{{t(\'Version\')}}</{tag}>\n'
              f'          <{tag} component="dd">{{process.env.VERSION}}</{tag}>')
        for tag in ('TextListItem', 'Content')
    }
    matches = [tag for tag, block in layouts.items() if block in about_content]
    already_branded = "['taap-core', 'taap-ui', 'receptor'] as const" in about_content
    if len(matches) > 1 or (not matches and not already_branded):
        raise RuntimeError('Unsupported ansible-ui About dialog')
    tag = matches[0] if matches else None
    replacement = """          {(['taap-core', 'taap-ui', 'receptor'] as const).map((name) => (
            <Fragment key={name}>
              <VERSION_TAG component="dt">{name}</VERSION_TAG>
              <VERSION_TAG component="dd">
                {error ? t('Unable to load RPM versions') : versions ? versions[name] ?? t('Not installed') : t('Loading…')}
              </VERSION_TAG>
            </Fragment>
          ))}""".replace('VERSION_TAG', tag or 'Content')
    if about_content.count(hook_anchor) != 1:
        raise RuntimeError('Unsupported ansible-ui About dialog')
    if about_import not in about_content:
        about_content = about_import + "import { Fragment } from 'react';\n" + about_content
    if hook not in about_content:
        about_content = about_content.replace(hook_anchor, hook_anchor + hook)
    if tag:
        about_content = about_content.replace(layouts[tag], replacement)
    role_filter_files = (
        'administration/management-jobs/ManagementJobPage/ManagementJobPage.tsx',
        'resources/templates/TemplatePage/TemplatePage.tsx',
        'resources/templates/WorkflowJobTemplatePage/WorkflowJobTemplatePage.tsx',
        'resources/projects/ProjectPage/ProjectPage.tsx',
    )
    role_filter_changes = []
    needs_role_filter_helper = False
    for name in role_filter_files:
        path = checkout / 'frontend' / 'awx' / name
        if not path.is_file():
            raise RuntimeError(f'Unsupported ansible-ui layout: missing {path}')
        content = path.read_text()
        if 'notification_admin_role' not in content:
            needs_role_filter_helper |= 'useNotificationAdminOrganizations()' in content
            continue
        direct = ("useGet<AwxItemsResponse<Organization>>(\n"
                  "    awxAPI`/organizations/?role_level=notification_admin_role`\n"
                  "  )")
        query = ("useGet<AwxItemsResponse<Organization>>(awxAPI`/organizations/`, {\n"
                 "    role_level: 'notification_admin_role',\n"
                 "  })")
        imports = (
            "import { AwxItemsResponse } from '../../../common/AwxItemsResponse';\n",
            "import { Organization } from '../../../interfaces/Organization';\n",
        )
        matches = sum(content.count(expression) for expression in (direct, query))
        if content.count('notification_admin_role') != 1 or matches != 1 or any(
            content.count(item) != 1 for item in imports
        ):
            raise RuntimeError(f'Unsupported notification permission filter in {path}')
        content = content.replace(direct, 'useNotificationAdminOrganizations()').replace(
            query, 'useNotificationAdminOrganizations()')
        role_import = ("import { useNotificationAdminOrganizations } from "
                       "'../../../common/useNotificationAdminOrganizations';\n")
        if re.search(r'\bAwxItemsResponse\b', content.replace(imports[0], '')):
            role_import += imports[0]
        content = content.replace(imports[0], role_import)
        if not re.search(r'\bOrganization\b', content.replace(imports[1], '')):
            content = content.replace(imports[1], '')
        if not re.search(r'\buseGet\s*(?:<|\()', content):
            content = content.replace('import { useGet, useGetItem }',
                                      'import { useGetItem }')
            content = content.replace("import { useGet } from '../../../../common/crud/useGet';\n", '')
        role_filter_changes.append((path, content))
        needs_role_filter_helper = True
    role_helpers = {
        name: (resources / name).read_text()
        for name in ('notificationPermission.ts', 'useNotificationAdminOrganizations.ts')
    } if needs_role_filter_helper else {}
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
    about.write_text(about_content)
    (about.parent / 'taapVersions.ts').write_text((resources / 'taapVersions.ts').read_text())
    for path, content in role_filter_changes:
        path.write_text(content)
    for name, content in role_helpers.items():
        (checkout / 'frontend' / 'awx' / 'common' / name).write_text(content)
    print('TAAP logo, favicon and display translations applied; build with PRODUCT=TAAP')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Usage: python3 brand_ui.py /path/to/ansible-ui')
    brand_ui(Path(sys.argv[1]).resolve(), Path(__file__).resolve().parent)
