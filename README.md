# TAAP - The Angry Automation Potato

Release resources for TAAP, an independently branded RPM build of AWX.

- `logo.png`: approved TAAP project logo.
- `logo-transparent.png`: original artwork with a transparent background.
- `logo-black.png`: black background and white-outlined lettering.
- `logo-transparent-outline.png`: transparent background and white-outlined
  lettering; used by default for the UI logo and favicon.
- `taap.spec.in`: version-independent RPM template with ReqPM-managed dependency
  blocks, Receptor integration and TAAP build-time UI branding.
- `taap-*.service.in`, `taap.target.in`, and configuration templates: rendered RPM
  extra sources. Generated specs and service/configuration files are not stored.
- `brand_ui.py`: branding overlay for the disposable ansible-ui source checkout.
- `brand_awx.py`, `taap_versions.py`, `taapVersions.ts`: the authenticated
  installed-RPM version endpoint and its About-dialog integration.
- `notificationPermission.ts`, `useNotificationAdminOrganizations.ts`: targeted
  notification-permission compatibility for the UI.
- `login-branding.css`: responsive login-only logo alignment; does not affect the masthead.

## ReqPM configuration

ReqPM clones committed Git contents; it does not read uncommitted working files.
Commit and push resource updates before building from a remote repository.

In the release configuration, set **Release resources** to
`https://github.com/MrMEEE/TAAP.git` (or a worker-local clone), choose the **Ref**,
and enable build network access for the UI. ReqPM reads `reqpm.yaml`, which
defines the `TAAP (AWX + Receptor)` template:

- ReqPM renders `taap.spec` and service/configuration sources from the `render`
  mapping before archiving sources and running the Mock prebuild. Application
  and Python versions come from the selected release source; Python dependency
  lists come from the dependency project, not a pinned inventory here.
- `values` in the manifest supply service account, application directory, ports,
  database name and UI repository defaults. Keep test settings and the runtime
  test script consistent if changing these deployment defaults.
- **UI git ref** selects a branch, tag or commit (default `main`); no upstream
  commit is hardcoded in the spec. Select a commit in ReqPM for reproducible UI
  builds.
- `reqpm/prepare.sh` runs in a mock chroot with network access before the SRPM is
  built. It vendors the Receptor sources for the **Receptor git ref** parameter
  (blank selects the latest stable tag) and updates `receptor_version` and
  `receptor_go_version` in the spec.
- Podman is a standard runtime requirement of the TAAP application RPM.
  Generic system/build dependencies remain in the spec template; additional
  Python requirements must be managed in the ReqPM dependency project.
- `reqpm/test.sh` sets up and checks the installed application for the release's
  **Test** button. The `test` section of `reqpm.yaml` also sets the EL version,
  web port and health check, and the test VM/container size.
  OpenShift tests require `/dev/fuse` and use a separate rootless Podman
  FUSE-overlay store; this avoids VFS layer duplication and supports AWX's
  certificate-directory overlay mounts. VM tests retain their normal storage.

Use **Fresh spec build** to load this spec, replacing the current package spec.
Normal builds preserve manual/AI fixes already saved in ReqPM. Back up any later
spec changes before replacing them.

Check the test script with `python3 -m unittest test_reqpm_setup`.

The complete resource repository is supplied to RPM as
`release-resources.tar.gz`, with a `release-resources/` top-level directory.
The spec extracts it during `%prep` and applies branding before the UI build.
Rendered files alongside the spec are also available individually as RPM sources;
the `.in` template inputs are not copied as individual sources.

`PRODUCT=TAAP` controls the document title and product-name displays. The overlay
replaces the login/header/About logo, favicon and visible AWX translation values.
The nginx config serves `/assets/` from the collected UI assets. Logo SVG wrappers
keep only a root `viewBox`. The masthead loads the same logo as an image instead
of an optimized inline SVG; login-only CSS centers the logo alongside the form.
For project, template, workflow and management-job pages, the overlay first
tries the UI's notification-admin role filter. If the backend specifically
rejects that role as invalid for organizations, it retries with the equivalent
`add_notificationtemplate` permission. Other errors remain visible, and UI
versions that no longer use the legacy filter are left unchanged.
The About dialog queries an authenticated TAAP endpoint for the installed
`taap-core`, `taap-ui` and `receptor` RPM version-release values, including
independently updated packages. An absent package is reported as not installed;
query failures are shown in the dialog. Existing upstream routes and copyright
notices remain unchanged.
The application RPMs are `taap`, `taap-core` and `taap-ui`. They provide the
legacy RPM names for dependencies but conflict with installed AWX RPMs; migration
from an existing AWX installation is not supported.

Services run as the `taap` user and group, with `taap-*.service` and
`taap.target` as the canonical systemd units. Compatibility aliases retain the
`awx-*` unit names. `taap-manage` aliases `awx-manage`, and `/etc/taap`,
`/var/lib/taap` and `/var/log/taap` alias the internal AWX configuration, data
and log paths. The separately bundled upstream `receptor` RPM, Python
dependencies and internal AWX paths retain their existing names.
Check the branding overlay and runtime test when updating the selected UI ref.
