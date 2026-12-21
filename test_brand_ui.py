import json
import struct
import tempfile
import unittest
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
            self.assertIn('data:image/png;base64,', (assets / 'awx-logo.svg').read_text())

    def test_unknown_ui_layout_fails_explicitly(self):
        with tempfile.TemporaryDirectory() as temporary:
            with self.assertRaisesRegex(RuntimeError, 'Unsupported ansible-ui layout'):
                brand_ui(Path(temporary), Path(temporary))


if __name__ == '__main__':
    unittest.main()
