"""Checks for the ReqPM runtime test script (reqpm/test.sh)."""
import os
import socket
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import ModuleType, SimpleNamespace
from unittest.mock import MagicMock, patch
from urllib.error import HTTPError

SCRIPT = (Path(__file__).parent / 'reqpm' / 'test.sh').read_text()


def section(start, end):
    return SCRIPT.split(start, 1)[1].split(end, 1)[0]


def bash(script, **env):
    return subprocess.run(['bash', '-eu', '-c', script], env={**os.environ, **env},
                          capture_output=True, text=True)


class TestScriptTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.tmp = Path(directory.name)

    def test_health_check_rejects_broken_ui_assets(self):
        code = section("python3 - \"$password_file\" <<'PY'\n", '\nPY\n')
        for missing, logo in ((True, False), (False, False), (True, True), (False, True)):
            path = '/assets/awx-logo.svg' if logo else '/static/awx/main.js'
            asset_url = 'https://127.0.0.1:8043' + path
            with self.subTest(missing=missing, logo=logo):
                def response(body, content_type='text/html'):
                    result = MagicMock()
                    result.__enter__.return_value = result
                    result.status = 200
                    result.headers = {'Content-Type': content_type}
                    result.read.return_value = body
                    return result

                opener = MagicMock()
                opener.open.side_effect = [
                    response(b'{"ha": false}', 'application/json'),
                    response(b'<html><script src="/static/awx/main.js"></script></html>'),
                    *([response(b'console.log("app");', 'application/javascript')] if logo else []),
                    HTTPError(asset_url, 403, 'Forbidden', None, None) if missing
                    else response(b'<html>Error instead of requested asset</html>'),
                ]
                password = self.tmp / 'password'
                password.write_text('admin')
                with patch('urllib.request.build_opener', return_value=opener), \
                        patch.object(sys, 'argv', ['check', str(password)]):
                    with self.assertRaises(HTTPError if missing else AssertionError):
                        exec(compile(code, '<runtime checks>', 'exec'), {})
                self.assertEqual(opener.open.call_args.args[0], asset_url)

    def test_dependency_check_accepts_renamed_application_rpms(self):
        check = section('step "Checking packaged dependencies"\n', '\nif [[ ${REQPM_CONTAINER_TEST')
        mocks = '''
awx-manage() { :; }
rpm() {
    case "$*" in
        "-q receptor postgresql-server valkey nginx podman") return 0 ;;
        "-qf awx-manage /var/lib/awx/public") printf 'taap-core\\ntaap-ui\\n' ;;
        *) echo "Unexpected RPM name check: $*" >&2; return 1 ;;
    esac
}
systemctl() { printf '%s\\n' "$TEST_ACCOUNT"; }
id() { [[ "$*" == "-gn $TEST_ACCOUNT" ]] && printf '%s\\n' "$TEST_ACCOUNT"; }
'''
        for account, expected in (('awx', 0), ('taap', 0), ('root', 1)):
            result = bash(mocks + check + '\nprintf "prefix=%s\\n" "$service_prefix"\n', TEST_ACCOUNT=account)
            self.assertEqual(result.returncode, expected, result.stderr)
            if expected == 0:
                self.assertIn(f'prefix={account}', result.stdout)

    def test_database_uses_service_account_for_peer_authentication(self):
        setup = section('step "Configuring PostgreSQL"\n', '\nstep "Configuring container networking"')
        setup = setup.replace('/var/lib/pgsql/data/PG_VERSION', '"$PG_VERSION"').replace(
            '/etc/tower/settings.py', '"$TEST_CONFIG"')
        version = self.tmp / 'PG_VERSION'
        version.write_text('17')
        mocks = '''
systemctl() { :; }
runuser() { printf '%s\\n' "$*" >> "$CALLS"; }
'''
        for account in ('awx', 'taap'):
            config, calls = self.tmp / f'{account}.py', self.tmp / f'{account}.calls'
            config.touch()
            result = bash(mocks + setup, service_user=account, PG_VERSION=str(version),
                          TEST_CONFIG=str(config), CALLS=str(calls))
            self.assertEqual(result.returncode, 0, result.stderr)
            namespace = {'DATABASES': {'default': {}}}
            exec(compile(config.read_text(), '<database settings>', 'exec'), namespace)
            self.assertEqual(namespace['DATABASES']['default']['USER'], account)
            self.assertIn(f'createuser {account}', calls.read_text())
            self.assertIn(f'createdb -O {account} awx', calls.read_text())

    def test_provisioning_registers_and_checks_controlplane(self):
        provision = section('step "Migrating AWX and provisioning instance"\n', 'cat "$password_file"')
        mocks = '''
uname() { printf 'test-node'; }
chown() { :; }
runuser() {
    if [[ "$*" == *"DEFAULT_CONTROL_PLANE_QUEUE_NAME"* && "${FAIL_CHECK:-0}" == 1 ]]; then return 1; fi
    printf '%s\\n' "$*"
}
'''
        for account in ('awx', 'taap'):
            result = bash(mocks + provision, service_user=account, service_group=account)
            self.assertEqual(result.returncode, 0, result.stderr)
            for queue in ('default', 'controlplane'):
                self.assertIn(f'-u {account} -- awx-manage register_queue --queuename {queue} '
                              '--hostnames test-node', result.stdout)
            self.assertIn('awx-manage register_default_execution_environments', result.stdout)
        self.assertIn('DEFAULT_CONTROL_PLANE_QUEUE_NAME', provision)
        self.assertIn('get_control_plane_execution_environment()', provision)
        self.assertIn("settings.DEFAULT_CONTAINER_RUN_OPTIONS = ['--network', 'pasta']", provision)
        failed = bash(mocks + provision, service_user='taap', service_group='taap', FAIL_CHECK='1')
        self.assertNotEqual(failed.returncode, 0)

    def test_container_network_install_is_idempotent(self):
        network = section('step "Configuring container networking"\n', '\nstep "Configuring AWX user session"')
        flag, installs = self.tmp / 'pasta', self.tmp / 'installs'
        mocks = '''
command() { [[ "$*" == '-v pasta' && -f "$PASTA_FLAG" ]]; }
dnf() { [[ "$*" == '-y install passt' ]] || return 1; touch "$PASTA_FLAG"; echo install >> "$INSTALLS"; }
'''
        for _ in range(2):
            result = bash(mocks + network, PASTA_FLAG=str(flag), INSTALLS=str(installs))
            self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(installs.read_text().splitlines(), ['install'])

    def test_test_container_uses_separate_fuse_overlay_store(self):
        original = 'if [[ ${REQPM_CONTAINER_TEST' + section(
            'if [[ ${REQPM_CONTAINER_TEST', '\nstep "Configuring PostgreSQL"')
        setup = original.replace('/dev/fuse', '/dev/null')
        flag, installs = self.tmp / 'fuse-overlayfs', self.tmp / 'installs'
        mocks = '''
command() {
    if [[ "$*" == '-v fuse-overlayfs' ]]; then [[ -f "$FUSE_FLAG" ]]; else builtin command "$@"; fi
}
dnf() { [[ "$*" == '-y install fuse-overlayfs' ]] || return 1; touch "$FUSE_FLAG"; echo install >> "$INSTALLS"; }
getent() { printf 'test:x:1:1::%s:/bin/bash\\n' "$TEST_HOME"; }
install() { shift 5; mkdir -p "$@"; }
chown() { :; }
'''
        account = subprocess.check_output(['id', '-un'], text=True).strip()
        group = subprocess.check_output(['id', '-gn'], text=True).strip()
        for _ in range(2):
            result = bash(mocks + setup, REQPM_CONTAINER_TEST='1', service_user=account,
                          service_group=group, TEST_HOME=str(self.tmp),
                          FUSE_FLAG=str(flag), INSTALLS=str(installs))
            self.assertEqual(result.returncode, 0, result.stderr)
        config = (self.tmp / '.config/containers/storage.conf.d/99-reqpm-test.conf').read_text()
        self.assertIn('driver = "overlay"', config)
        self.assertIn(f'graphroot = "{self.tmp}/.local/share/containers/reqpm-test-overlay"', config)
        self.assertIn(f'runroot = "/run/user/{os.getuid()}/reqpm-test-overlay"', config)
        self.assertIn('mount_program = "/usr/bin/fuse-overlayfs"', config)
        self.assertEqual(installs.read_text().splitlines(), ['install'])
        missing = bash(mocks + original.replace('/dev/fuse', str(self.tmp / 'no-fuse')),
                       REQPM_CONTAINER_TEST='1', service_user=account, service_group=group,
                       TEST_HOME=str(self.tmp), FUSE_FLAG=str(flag), INSTALLS=str(installs))
        self.assertNotEqual(missing.returncode, 0)
        self.assertIn('requires', missing.stderr)

    def test_user_session_is_enabled_before_services(self):
        session = section('step "Configuring AWX user session"\n', '\nstep "Configuring container user namespaces"')
        session = session.replace('/run/user/', '"$TEST_RUNTIME"/').replace(
            '/etc/systemd/system/', '"$TEST_SYSTEMD"/')
        runtime = self.tmp / 'run'
        (runtime / '991').mkdir(parents=True)
        bus = socket.socket(socket.AF_UNIX)
        self.addCleanup(bus.close)
        bus.bind(str(runtime / '991' / 'bus'))
        calls = self.tmp / 'calls'
        mocks = '''
id() { [[ "$*" == "-u $service_user" ]] || return 1; echo 991; }
loginctl() { printf 'loginctl %s\\n' "$*" >> "$CALLS"; }
systemctl() { printf 'systemctl %s\\n' "$*" >> "$CALLS"; }
'''
        for account in ('awx', 'taap'):
            calls.unlink(missing_ok=True)
            result = bash(mocks + session, TEST_RUNTIME=str(runtime), TEST_SYSTEMD=str(self.tmp / 'systemd'),
                          CALLS=str(calls), service_user=account, service_prefix=account)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(calls.read_text().splitlines(),
                             [f'loginctl enable-linger {account}', 'systemctl start user@991.service'])
            for service in (f'{account}-dispatcher', f'{account}-receptor'):
                dropin = self.tmp / 'systemd' / f'{service}.service.d' / 'reqpm-user-manager.conf'
                self.assertEqual(dropin.read_text(), '[Unit]\nRequires=user@991.service\nAfter=user@991.service\n')

    def test_subordinate_ranges_avoid_existing_allocations(self):
        code = section('step "Configuring container user namespaces"\npython3 - "$service_user" <<\'PY\'\n',
                       '\nPY\n')
        contents = {'/etc/subuid': 'other:100000:65536\n',
                    '/etc/subgid': 'other:100000:131072\n'}

        def read_text(path):
            return contents[str(path)]

        with patch('pathlib.Path.read_text', read_text), \
                patch('pwd.getpwnam', return_value=SimpleNamespace(pw_uid=991)), \
                patch.object(sys, 'argv', ['setup', 'taap']), \
                patch('subprocess.run') as run:
            exec(compile(code, '<subordinate IDs>', 'exec'), {})
            self.assertEqual(run.call_args_list[0].args[0],
                             ['usermod', '--add-subuids', '165536-231071',
                              '--add-subgids', '231072-296607', 'taap'])
            self.assertIn('podman system migrate', run.call_args_list[1].args[0][-1])
            contents['/etc/subuid'] += 'taap:165536:65536\n'
            contents['/etc/subgid'] += '991:231072:65536\n'
            run.reset_mock()
            exec(compile(code, '<subordinate IDs>', 'exec'), {})
            run.assert_not_called()
            contents['/etc/subuid'] = 'taap:100000:100\n'
            with self.assertRaisesRegex(RuntimeError, 'no sufficiently large'):
                exec(compile(code, '<subordinate IDs>', 'exec'), {})

    def test_user_session_requires_systemd_cgroup_manager(self):
        namespaces = SCRIPT.split('step "Configuring container user namespaces"\n', 1)[1]
        check = namespaces.split('\nPY\n', 1)[1].split('\nstep "Configuring Valkey Unix socket"', 1)[0]
        mock = 'runuser() { printf "%s\\n" "$TEST_MANAGER"; }\n'
        for manager, expected in (('systemd', 0), ('cgroupfs', 1)):
            result = bash(mock + check, TEST_MANAGER=manager, service_user='taap')
            self.assertEqual(result.returncode, expected, result.stderr)

    def test_organization_default_is_idempotent_and_preserves_conflicts(self):
        code = section('runuser -u "$service_user" -- awx-manage shell <<\'PY\'\n', '\nPY\n')
        org = SimpleNamespace(pk=10, default_environment_id=None, default_environment=None, save=MagicMock())
        ee = SimpleNamespace(pk=42, organization_id=10, image='quay.io/ansible/awx-ee:latest', pull='always')
        models = ModuleType('awx.main.models')
        models.Organization = SimpleNamespace(objects=MagicMock())
        models.ExecutionEnvironment = SimpleNamespace(objects=MagicMock())
        models.Organization.objects.get_or_create.return_value = (org, True)
        models.ExecutionEnvironment.objects.get_or_create.return_value = (ee, True)
        models.ExecutionEnvironment.objects.filter.return_value.first.return_value = None
        models.ExecutionEnvironment.objects.filter.return_value.exists.return_value = False
        django_db = ModuleType('django.db')
        django_db.transaction = SimpleNamespace(atomic=MagicMock())
        modules = {'awx': ModuleType('awx'), 'awx.main': ModuleType('awx.main'), 'awx.main.models': models,
                   'django': ModuleType('django'), 'django.db': django_db}
        with patch.dict(sys.modules, modules):
            exec(compile(code, '<test defaults>', 'exec'), {})
            models.ExecutionEnvironment.objects.get_or_create.assert_called_with(
                name='AWX-EE',
                defaults={'organization': org, 'image': 'quay.io/ansible/awx-ee:latest', 'pull': 'always'},
            )
            self.assertIs(org.default_environment, ee)
            org.default_environment_id = ee.pk
            exec(compile(code, '<test defaults>', 'exec'), {})
            org.save.assert_called_once_with(update_fields=['default_environment'])
            models.ExecutionEnvironment.objects.filter.return_value.first.return_value = SimpleNamespace(
                organization_id=11)
            exec(compile(code, '<test defaults>', 'exec'), {})
            self.assertEqual(models.ExecutionEnvironment.objects.get_or_create.call_args.kwargs['name'],
                             'Test AWX-EE')
            org.default_environment_id = 99
            with self.assertRaisesRegex(RuntimeError, 'different default'):
                exec(compile(code, '<test defaults>', 'exec'), {})
            org.default_environment_id = ee.pk
            ee.pull = 'never'
            with self.assertRaisesRegex(RuntimeError, 'different settings'):
                exec(compile(code, '<test defaults>', 'exec'), {})


if __name__ == '__main__':
    unittest.main()
