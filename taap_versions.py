"""Authenticated installed-package information for the TAAP About dialog."""

import logging
import subprocess

from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

logger = logging.getLogger(__name__)
PACKAGES = ('taap-core', 'taap-ui', 'receptor')


def installed_versions():
    versions = {}
    for package in PACKAGES:
        result = subprocess.run(
            ['/usr/bin/rpm', '-q', '--qf', '%{VERSION}-%{RELEASE}', package],
            capture_output=True, text=True, timeout=5,
            env={'LC_ALL': 'C', 'PATH': '/usr/bin:/bin'},
        )
        if result.returncode == 0 and result.stdout:
            versions[package] = result.stdout
        elif result.returncode == 1 and result.stdout.strip() == f'package {package} is not installed':
            versions[package] = None
        else:
            raise RuntimeError(f'RPM query failed for {package}: {result.stderr.strip()}')
    return versions


class TaapVersionsView(APIView):
    permission_classes = [IsAuthenticated]

    # AWX's URL patterns pass ``version`` to every /api/v2/ view.
    def get(self, request, *args, **kwargs):
        try:
            return Response(installed_versions())
        except (OSError, subprocess.TimeoutExpired, RuntimeError):
            logger.exception('Could not query installed TAAP RPM versions')
            return Response({'detail': 'Could not query installed RPM versions.'}, status=500)
