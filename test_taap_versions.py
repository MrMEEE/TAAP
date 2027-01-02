import importlib.util
import subprocess
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from brand_awx import brand_awx


class AwxOverlayTests(unittest.TestCase):
    def test_api_overlay_is_idempotent_and_rejects_unknown_layout(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            urls = root / 'awx/api/urls/urls.py'
            urls.parent.mkdir(parents=True)
            (root / 'awx/api/views').mkdir()
            urls.write_text('v2_urls = [\n]\n')
            resources = Path(__file__).parent
            brand_awx(root, resources)
            brand_awx(root, resources)
            self.assertEqual(urls.read_text().count('TaapVersionsView.as_view()'), 1)
            self.assertEqual((root / 'awx/api/views/taap_versions.py').read_text(),
                             (resources / 'taap_versions.py').read_text())
            urls.write_text('unexpected layout\n')
            with self.assertRaisesRegex(RuntimeError, 'Unsupported AWX API URL layout'):
                brand_awx(root, resources)


HAS_DRF = importlib.util.find_spec('rest_framework') is not None
if HAS_DRF:
    import django
    from django.conf import settings
    if not settings.configured:
        settings.configure(
            SECRET_KEY='test-only',
            INSTALLED_APPS=['django.contrib.auth', 'django.contrib.contenttypes', 'rest_framework'],
            REST_FRAMEWORK={'UNAUTHENTICATED_USER': None},
        )
    django.setup()
    from rest_framework.test import APIRequestFactory, force_authenticate
    import taap_versions


@unittest.skipUnless(HAS_DRF, 'Django REST Framework is required')
class VersionApiTests(unittest.TestCase):
    @patch('taap_versions.subprocess.run')
    def test_queries_current_versions_and_missing_package(self, run):
        run.side_effect = [
            subprocess.CompletedProcess([], 0, '1.2-3.el10', ''),
            subprocess.CompletedProcess([], 0, '1.4-5.el10', ''),
            subprocess.CompletedProcess([], 1, 'package receptor is not installed\n', ''),
        ]
        self.assertEqual(taap_versions.installed_versions(), {
            'taap-core': '1.2-3.el10', 'taap-ui': '1.4-5.el10', 'receptor': None,
        })
        self.assertEqual([call.args[0][-1] for call in run.call_args_list],
                         ['taap-core', 'taap-ui', 'receptor'])

    @patch('taap_versions.subprocess.run')
    def test_api_requires_authentication_and_reports_rpm_errors(self, run):
        factory = APIRequestFactory()
        view = taap_versions.TaapVersionsView.as_view()
        self.assertEqual(view(factory.get('/')).status_code, 403)
        run.side_effect = subprocess.TimeoutExpired('rpm', 5)
        request = factory.get('/')
        force_authenticate(request, user=SimpleNamespace(is_authenticated=True))
        with self.assertLogs('taap_versions', level='ERROR'):
            response = view(request)
        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.data, {'detail': 'Could not query installed RPM versions.'})

    @patch('taap_versions.subprocess.run')
    def test_authenticated_api_returns_installed_versions(self, run):
        run.side_effect = [
            subprocess.CompletedProcess([], 0, '1.0-1', ''),
            subprocess.CompletedProcess([], 0, '1.1-2', ''),
            subprocess.CompletedProcess([], 0, '2.0-3', ''),
        ]
        request = APIRequestFactory().get('/')
        force_authenticate(request, user=SimpleNamespace(is_authenticated=True))
        response = taap_versions.TaapVersionsView.as_view()(request, version='v2')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data, {'taap-core': '1.0-1', 'taap-ui': '1.1-2', 'receptor': '2.0-3'})


if __name__ == '__main__':
    unittest.main()
