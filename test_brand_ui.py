import json
import shutil
import struct
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from brand_ui import brand_ui


class BrandingTests(unittest.TestCase):
    def test_branding_preserves_keys_identifiers_and_upstream_links(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            checkout = root / 'ui'
            assets = checkout / 'frontend' / 'assets'
            assets.mkdir(parents=True)
            for name in ('awx-logo.svg', 'awx-icon.svg'):
                (assets / name).write_text('<svg/>')
            login = checkout / 'frontend' / 'awx' / 'main' / 'AwxLogin.tsx'
            login.parent.mkdir(parents=True)
            login.write_text('export function AwxLogin() {}\n')
            masthead = login.with_name('AwxMasthead.tsx')
            masthead.write_text("import AwxBrand from '../../assets/awx-logo.svg';\n"
                                'const brand = <AwxBrand style={{ height: 60 }} />;\n')
            role_files = [
                'administration/management-jobs/ManagementJobPage/ManagementJobPage.tsx',
                'resources/templates/TemplatePage/TemplatePage.tsx',
                'resources/templates/WorkflowJobTemplatePage/WorkflowJobTemplatePage.tsx',
                'resources/projects/ProjectPage/ProjectPage.tsx',
            ]
            for name in role_files:
                path = checkout / 'frontend' / 'awx' / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("role_level: 'notification_admin_role'\n")
            css = '.pf-v5-c-login__header { align-self: center; }\n'
            (root / 'login-branding.css').write_text(css)
            translations = checkout / 'locales' / 'en' / 'translation.json'
            translations.parent.mkdir(parents=True)
            original = {
                'AWX': 'A_W_X',
                'Welcome to AWX': 'Welcome to AWX',
                'link': 'https://example.com/AWX/project',
                'identifier': 'AWX_API_PREFIX',
                'nested': ['Ansible AWX'],
                'copyright': 'Copyright Red Hat, Inc.',
            }
            translations.write_text(json.dumps(original))
            image = b'\x89PNG\r\n\x1a\n' + b'\0' * 8 + struct.pack('>II', 32, 32)
            (root / 'logo-transparent-outline.png').write_bytes(image)
            brand_ui(checkout, root)
            result = json.loads(translations.read_text())
            self.assertEqual(original.keys(), result.keys())
            self.assertEqual(result['AWX'], 'TAAP')
            self.assertEqual(result['Welcome to AWX'], 'Welcome to TAAP')
            self.assertEqual(result['nested'], ['Ansible TAAP'])
            for name in ('link', 'identifier', 'copyright'):
                self.assertEqual(result[name], original[name])
            svg = (assets / 'awx-logo.svg').read_text()
            self.assertIn('data:image/png;base64,', svg)
            element = ET.fromstring(svg)
            self.assertEqual(element.attrib['viewBox'], '0 0 32 32')
            self.assertNotIn('width', element.attrib)
            self.assertNotIn('height', element.attrib)
            brand_ui(checkout, root)
            self.assertEqual(login.read_text().count("import './taap-login-branding.css';"), 1)
            self.assertEqual((login.parent / 'taap-login-branding.css').read_text(), css)
            self.assertIn('<img src="/assets/awx-logo.svg" alt="TAAP"', masthead.read_text())
            self.assertNotIn('import AwxBrand', masthead.read_text())
            for name in role_files:
                self.assertEqual((checkout / 'frontend' / 'awx' / name).read_text(),
                                 "role_level: 'add_notificationtemplate'\n")
            (checkout / 'frontend' / 'awx' / role_files[0]).write_text('unexpected filter\n')
            with self.assertRaisesRegex(RuntimeError, 'Unsupported notification permission filter'):
                brand_ui(checkout, root)

    def test_unknown_ui_layout_fails_explicitly(self):
        with tempfile.TemporaryDirectory() as temporary:
            with self.assertRaisesRegex(RuntimeError, 'Unsupported ansible-ui layout'):
                brand_ui(Path(temporary), Path(temporary))


@unittest.skipUnless(shutil.which('rpmspec'), 'rpmspec is required')
class PackagingTests(unittest.TestCase):
    def test_taap_package_names_dependencies_and_legacy_conflicts(self):
        source = Path(__file__).with_name('taap.spec').read_text()
        for with_ui in (True, False):
            with self.subTest(with_ui=with_ui), tempfile.TemporaryDirectory() as temporary:
                spec = Path(temporary) / 'taap.spec'
                spec.write_text(source if with_ui else source.replace('%global with_ui 1',
                                                                     '%global with_ui 0'))
                result = subprocess.run(
                    ['rpmspec', '-q', '--rpms', '--qf',
                     '%{NAME}\t[%{REQUIRENAME} ]\t[%{PROVIDENAME} ]\t'
                     '[%{CONFLICTNAME} ]\t[%{OBSOLETENAME} ]\n',
                     str(spec)], capture_output=True, text=True, check=True,
                )
                packages = {}
                for line in result.stdout.splitlines():
                    name, requires, provides, conflicts, obsoletes = line.split('\t')
                    packages[name] = [set(value.split()) for value in
                                      (requires, provides, conflicts, obsoletes)]
                self.assertEqual(set(packages), {'taap', 'taap-core', 'receptor'} |
                                 ({'taap-ui'} if with_ui else set()))
                self.assertIn('taap-core', packages['taap'][0])
                self.assertEqual('taap-ui' in packages['taap'][0], with_ui)
                self.assertTrue({'user(taap)', 'group(taap)'} <= packages['taap'][1])
                for name, old in (('taap', 'awx-rpm'), ('taap-core', 'awx-core'),
                                  ('taap-ui', 'awx-ui')):
                    if name not in packages:
                        continue
                    requires, provides, conflicts, obsoletes = packages[name]
                    self.assertFalse(requires & {'awx-rpm', 'awx-core', 'awx-ui'})
                    self.assertIn(old, provides)
                    self.assertIn(old, conflicts)
                    self.assertNotIn(old, obsoletes)

    def test_packaged_units_and_configuration_sources_exist(self):
        root = Path(__file__).parent
        spec = (root / 'taap.spec').read_text()
        services = ('web', 'daphne', 'dispatcher', 'callback-receiver', 'wsrelay',
                    'ws-heartbeat', 'cache-clear', 'receptor')
        for unit in services:
            path = root / f'taap-{unit}.service'
            text = path.read_text()
            self.assertIn('User=taap\n', text)
            self.assertIn('Group=taap\n', text)
            self.assertIn('PartOf=taap.target\n', text)
            self.assertIn('WantedBy=taap.target\n', text)
            self.assertIn(f'{path.name}\n', spec)
        target = (root / 'taap.target').read_text()
        for unit in services:
            self.assertIn(f'taap-{unit}.service', target)
        for filename in ('taap-settings.py', 'taap-uwsgi.ini', 'taap-nginx.conf',
                         'taap-receptor.conf'):
            self.assertTrue((root / filename).is_file())
            self.assertIn(f'{filename}\n', spec)


if __name__ == '__main__':
    unittest.main()
