# PEP 440 version handed to setuptools_scm / awx.get_version (the tarball has no .git)
%global pyversion 24.6.1.post992
# Build the web UI from ansible-ui with npm (needs network access in mock;
# ReqPM sets this from the release's "Allow network" option)
%global with_ui 1
%global ui_git_repo https://github.com/ansible/ansible-ui.git
%global ui_git_ref 96dcf0bc903780360e13c5614c35662d75157c05
%global awx_home /var/lib/awx

# Both are updated by reqpm/prepare.sh to match the vendored Receptor
%global receptor_version 1.6.10
%global receptor_go_version 1.25.0
Name:           taap
Version:        24.6.1^20261120gitf323b9a
%global reqpm_awx_version %{version}
Release:        1%{?dist}
Summary:        TAAP - The Angry Automation Potato
Provides:       awx-rpm = %{reqpm_awx_version}-%{release}
Provides:       user(taap)
Provides:       group(taap)
Conflicts:      awx-rpm

License:        Apache-2.0
URL:            https://github.com/ansible/awx.git
Source0:        %{name}-%{reqpm_awx_version}.tar.gz
Source14:       receptor-src.tar.gz
Source15:       release-resources.tar.gz
BuildRequires:  golang >= %{receptor_go_version}
Source1:        taap-settings.py
Source2:        taap-uwsgi.ini
Source3:        taap-nginx.conf
Source4:        taap-receptor.conf
Source5:        taap-web.service
Source6:        taap-daphne.service
Source7:        taap-dispatcher.service
Source8:        taap-callback-receiver.service
Source9:        taap-wsrelay.service
Source10:       taap-ws-heartbeat.service
Source11:       taap-cache-clear.service
Source12:       taap-receptor.service
Source13:       taap.target


BuildRequires:  python3-devel
BuildRequires: libpq-devel
BuildRequires:  pyproject-rpm-macros
BuildRequires:  python3-pip
BuildRequires:  python3-setuptools
BuildRequires:  python3-wheel
BuildRequires:  systemd-rpm-macros
# Imported by AWX but not declared as a dependency
BuildRequires:  python3dist(logutils)
%if %{with_ui}
BuildRequires:  git-core
BuildRequires:  nodejs
BuildRequires:  npm
# collectstatic imports the AWX settings, so the full dependency set is needed
# ReqPM:project-buildrequires-begin
BuildRequires:  python3dist(adal)
BuildRequires:  python3dist(aiodns)
BuildRequires:  python3dist(aiofiles)
BuildRequires:  python3dist(aiohappyeyeballs)
BuildRequires:  python3dist(aiohttp)
BuildRequires:  python3dist(aiohttp-retry)
BuildRequires:  python3dist(aiosignal)
BuildRequires:  python3dist(ansi2html)
BuildRequires:  python3dist(ansible-runner)
BuildRequires:  python3dist(anyio)
BuildRequires:  python3dist(asgiref)
BuildRequires:  python3dist(asn1)
BuildRequires:  python3dist(async-timeout)
BuildRequires:  python3dist(attrs)
BuildRequires:  python3dist(autobahn)
BuildRequires:  python3dist(autocommand)
BuildRequires:  python3dist(automat)
BuildRequires:  python3dist(awx-plugins-core)
BuildRequires:  python3dist(awx-plugins-interfaces)
BuildRequires:  python3dist(azure-core)
BuildRequires:  python3dist(azure-identity)
BuildRequires:  python3dist(azure-keyvault)
BuildRequires:  python3dist(azure-keyvault-certificates)
BuildRequires:  python3dist(azure-keyvault-keys)
BuildRequires:  python3dist(azure-keyvault-secrets)
BuildRequires:  python3dist(backports-tarfile)
BuildRequires:  python3dist(backports-zoneinfo)
BuildRequires:  python3dist(backports-zstd)
BuildRequires:  python3dist(boto3)
BuildRequires:  python3dist(botocore)
BuildRequires:  python3dist(brotli)
BuildRequires:  python3dist(brotlicffi)
BuildRequires:  python3dist(build)
BuildRequires:  python3dist(cachecontrol)
BuildRequires:  python3dist(cachetools)
BuildRequires:  python3dist(calver)
BuildRequires:  python3dist(certifi)
BuildRequires:  python3dist(cffi)
BuildRequires:  python3dist(changelog-chug)
BuildRequires:  python3dist(channels)
BuildRequires:  python3dist(channels-redis)
BuildRequires:  python3dist(charset-normalizer)
BuildRequires:  python3dist(cleo)
BuildRequires:  python3dist(click)
BuildRequires:  python3dist(coherent-licensed)
BuildRequires:  python3dist(colorama)
BuildRequires:  python3dist(constantly)
BuildRequires:  python3dist(crashtest)
BuildRequires:  python3dist(cryptography)
BuildRequires:  python3dist(cython)
BuildRequires:  python3dist(daphne)
BuildRequires:  python3dist(dispatcherd)
BuildRequires:  python3dist(distlib)
BuildRequires:  python3dist(distro)
BuildRequires:  python3dist(django)
BuildRequires:  python3dist(django-ansible-base)
BuildRequires:  python3dist(django-cors-headers)
BuildRequires:  python3dist(django-crum)
BuildRequires:  python3dist(django-extensions)
BuildRequires:  python3dist(django-flags)
BuildRequires:  python3dist(django-guid)
BuildRequires:  python3dist(django-polymorphic)
BuildRequires:  python3dist(django-solo)
BuildRequires:  python3dist(djangorestframework)
BuildRequires:  python3dist(djangorestframework-yaml)
BuildRequires:  python3dist(docutils)
BuildRequires:  python3dist(drf-spectacular)
BuildRequires:  python3dist(dulwich)
BuildRequires:  python3dist(dunamai)
BuildRequires:  python3dist(durationpy)
BuildRequires:  python3dist(dynaconf)
BuildRequires:  python3dist(enum-compat)
BuildRequires:  python3dist(exceptiongroup)
BuildRequires:  python3dist(expandvars)
BuildRequires:  python3dist(fastjsonschema)
BuildRequires:  python3dist(filelock)
BuildRequires:  python3dist(findpython)
BuildRequires:  python3dist(flit-core)
BuildRequires:  python3dist(flit-scm)
BuildRequires:  python3dist(frozenlist)
BuildRequires:  python3dist(gitdb)
BuildRequires:  python3dist(gitpython)
BuildRequires:  python3dist(googleapis-common-protos)
BuildRequires:  python3dist(grpcio)
BuildRequires:  python3dist(h11)
BuildRequires:  python3dist(hatch-fancy-pypi-readme)
BuildRequires:  python3dist(hatch-vcs)
BuildRequires:  python3dist(hatchling)
BuildRequires:  python3dist(hiredis)
BuildRequires:  python3dist(httpcore)
BuildRequires:  python3dist(httpcore2)
BuildRequires:  python3dist(httpx)
BuildRequires:  python3dist(httpx2)
BuildRequires:  python3dist(httpx2-jsfetch)
BuildRequires:  python3dist(hyperlink)
BuildRequires:  python3dist(id)
BuildRequires:  python3dist(idna)
BuildRequires:  python3dist(importlib-metadata)
BuildRequires:  python3dist(importlib-resources)
BuildRequires:  python3dist(incremental)
BuildRequires:  python3dist(inflection)
BuildRequires:  python3dist(installer)
BuildRequires:  python3dist(irc)
BuildRequires:  python3dist(isodate)
BuildRequires:  python3dist(jaraco-classes)
BuildRequires:  python3dist(jaraco-collections)
BuildRequires:  python3dist(jaraco-context)
BuildRequires:  python3dist(jaraco-functools)
BuildRequires:  python3dist(jaraco-logging)
BuildRequires:  python3dist(jaraco-stream)
BuildRequires:  python3dist(jaraco-text)
BuildRequires:  python3dist(jeepney)
BuildRequires:  python3dist(jinja2)
BuildRequires:  python3dist(jmespath)
BuildRequires:  python3dist(jq)
BuildRequires:  python3dist(json-log-formatter)
BuildRequires:  python3dist(jsonschema)
BuildRequires:  python3dist(jsonschema-specifications)
BuildRequires:  python3dist(keyring)
BuildRequires:  python3dist(kubernetes)
BuildRequires:  python3dist(lockfile)
BuildRequires:  python3dist(logutils)
BuildRequires:  python3dist(markdown)
BuildRequires:  python3dist(markdown-it-py)
BuildRequires:  python3dist(markupsafe)
BuildRequires:  python3dist(maturin)
BuildRequires:  python3dist(mdurl)
BuildRequires:  python3dist(more-itertools)
BuildRequires:  python3dist(msal)
BuildRequires:  python3dist(msal-extensions)
BuildRequires:  python3dist(msgpack)
BuildRequires:  python3dist(msrest)
BuildRequires:  python3dist(msrestazure)
BuildRequires:  python3dist(multidict)
BuildRequires:  python3dist(nh3)
BuildRequires:  python3dist(ninja)
BuildRequires:  python3dist(oauthlib)
BuildRequires:  python3dist(opa-python-client)
BuildRequires:  python3dist(openshift)
BuildRequires:  python3dist(opentelemetry-api)
BuildRequires:  python3dist(opentelemetry-exporter-otlp)
BuildRequires:  python3dist(opentelemetry-exporter-otlp-proto-common)
BuildRequires:  python3dist(opentelemetry-exporter-otlp-proto-grpc)
BuildRequires:  python3dist(opentelemetry-exporter-otlp-proto-http)
BuildRequires:  python3dist(opentelemetry-instrumentation)
BuildRequires:  python3dist(opentelemetry-instrumentation-logging)
BuildRequires:  python3dist(opentelemetry-proto)
BuildRequires:  python3dist(opentelemetry-sdk)
BuildRequires:  python3dist(opentelemetry-semantic-conventions)
BuildRequires:  python3dist(packaging)
BuildRequires:  python3dist(pathspec)
BuildRequires:  python3dist(pbr)
BuildRequires:  python3dist(pbs-installer)
BuildRequires:  python3dist(pdm-backend)
BuildRequires:  python3dist(pexpect)
BuildRequires:  python3dist(pip)
BuildRequires:  python3dist(pkgconfig)
BuildRequires:  python3dist(pkginfo)
BuildRequires:  python3dist(platformdirs)
BuildRequires:  python3dist(pluggy)
BuildRequires:  python3dist(poetry)
BuildRequires:  python3dist(poetry-core)
BuildRequires:  python3dist(prometheus-client)
BuildRequires:  python3dist(propcache)
BuildRequires:  python3dist(protobuf)
BuildRequires:  python3dist(psutil)
BuildRequires:  python3dist(psycopg)
BuildRequires:  python3dist(ptyprocess)
BuildRequires:  python3dist(puccinialin)
BuildRequires:  python3dist(pyasn1)
BuildRequires:  python3dist(pyasn1-modules)
BuildRequires:  python3dist(pycares)
BuildRequires:  python3dist(pycparser)
BuildRequires:  python3dist(pygerduty)
BuildRequires:  python3dist(pygithub)
BuildRequires:  python3dist(pygments)
BuildRequires:  python3dist(pyjwt)
BuildRequires:  python3dist(pynacl)
BuildRequires:  python3dist(pyopenssl)
BuildRequires:  python3dist(pyparsing)
BuildRequires:  python3dist(pyproject-hooks)
BuildRequires:  python3dist(pytest-runner)
BuildRequires:  python3dist(python-daemon)
BuildRequires:  python3dist(python-dateutil)
BuildRequires:  python3dist(python-discovery)
BuildRequires:  python3dist(python-dsv-sdk)
BuildRequires:  python3dist(python-string-utils)
BuildRequires:  python3dist(python-tss-sdk)
BuildRequires:  python3dist(pytz)
BuildRequires:  python3dist(pywin32-ctypes)
BuildRequires:  python3dist(pyyaml)
BuildRequires:  python3dist(pyzstd)
BuildRequires:  python3dist(rapidfuzz)
BuildRequires:  python3dist(readme-renderer)
BuildRequires:  python3dist(receptorctl)
BuildRequires:  python3dist(redis)
BuildRequires:  python3dist(referencing)
BuildRequires:  python3dist(regex)
BuildRequires:  python3dist(requests)
BuildRequires:  python3dist(requests-oauthlib)
BuildRequires:  python3dist(requests-toolbelt)
BuildRequires:  python3dist(rfc3986)
BuildRequires:  python3dist(rich)
BuildRequires:  python3dist(rpds-py)
BuildRequires:  python3dist(s3transfer)
BuildRequires:  python3dist(scikit-build-core)
BuildRequires:  python3dist(secretstorage)
BuildRequires:  python3dist(semantic-version)
BuildRequires:  python3dist(semver)
BuildRequires:  python3dist(service-identity)
BuildRequires:  python3dist(setuptools)
BuildRequires:  python3dist(setuptools-rust)
BuildRequires:  python3dist(setuptools-scm)
BuildRequires:  python3dist(setuptools-twine)
BuildRequires:  python3dist(shellingham)
BuildRequires:  python3dist(six)
BuildRequires:  python3dist(slack-sdk)
BuildRequires:  python3dist(smmap)
BuildRequires:  python3dist(sqlparse)
BuildRequires:  python3dist(tempora)
BuildRequires:  python3dist(tomli)
BuildRequires:  python3dist(tomlkit)
BuildRequires:  python3dist(tqdm)
BuildRequires:  python3dist(trove-classifiers)
BuildRequires:  python3dist(truststore)
BuildRequires:  python3dist(twilio)
BuildRequires:  python3dist(twine)
BuildRequires:  python3dist(twisted)
BuildRequires:  python3dist(txaio)
BuildRequires:  python3dist(typing-extensions)
BuildRequires:  python3dist(tzdata)
BuildRequires:  python3dist(uritemplate)
BuildRequires:  python3dist(urllib3)
BuildRequires:  python3dist(uv-build)
BuildRequires:  python3dist(uv-dynamic-versioning)
BuildRequires:  python3dist(uwsgi)
BuildRequires:  python3dist(uwsgitop)
BuildRequires:  python3dist(versioneer)
BuildRequires:  python3dist(virtualenv)
BuildRequires:  python3dist(websocket-client)
BuildRequires:  python3dist(wheel)
BuildRequires:  python3dist(wrapt)
BuildRequires:  python3dist(xattr)
BuildRequires:  python3dist(yarl)
BuildRequires:  python3dist(zipp)
BuildRequires:  python3dist(zope-interface)
BuildRequires:  python3dist(zstandard)
# ReqPM:project-buildrequires-end
%endif

Requires:       taap-core = %{reqpm_awx_version}-%{release}
%if %{with_ui}
Requires:       taap-ui = %{reqpm_awx_version}-%{release}
%endif
Requires:       nginx
Requires:       (redis or valkey)
Requires:       openssl
Recommends:     receptor
Recommends:     postgresql-server
Requires(pre):  shadow-utils
%{?systemd_requires}

%description
TAAP provides a web-based user interface, REST API and task engine built on top of Ansible and AWX.

This package contains the configuration, systemd services and nginx front end.

%package -n taap-core
Provides:       awx-core = %{reqpm_awx_version}-%{release}
Conflicts:      awx-core
Requires:       python3dist(django-ansible-base) >= 2026.11.19
Requires:       python3dist(dispatcherd) >= 2026.3.25
BuildArch:      noarch
Summary:        TAAP Python application and awx-manage
Requires:       gettext
Requires:       git-core
Requires:       xmlsec1
Requires:       xmlsec1-openssl
Requires:       libpq
Recommends:     ansible-core
Requires:       python3dist(logutils)
# ReqPM:project-requires-begin
Requires:       python3dist(adal)
Requires:       python3dist(aiodns)
Requires:       python3dist(aiofiles)
Requires:       python3dist(aiohappyeyeballs)
Requires:       python3dist(aiohttp)
Requires:       python3dist(aiohttp-retry)
Requires:       python3dist(aiosignal)
Requires:       python3dist(ansi2html)
Requires:       python3dist(ansible-runner)
Requires:       python3dist(anyio)
Requires:       python3dist(asgiref)
Requires:       python3dist(asn1)
Requires:       python3dist(async-timeout)
Requires:       python3dist(attrs)
Requires:       python3dist(autobahn)
Requires:       python3dist(autocommand)
Requires:       python3dist(automat)
Requires:       python3dist(awx-plugins-core)
Requires:       python3dist(awx-plugins-interfaces)
Requires:       python3dist(azure-core)
Requires:       python3dist(azure-identity)
Requires:       python3dist(azure-keyvault)
Requires:       python3dist(azure-keyvault-certificates)
Requires:       python3dist(azure-keyvault-keys)
Requires:       python3dist(azure-keyvault-secrets)
Requires:       python3dist(backports-tarfile)
Requires:       python3dist(backports-zoneinfo)
Requires:       python3dist(backports-zstd)
Requires:       python3dist(boto3)
Requires:       python3dist(botocore)
Requires:       python3dist(brotli)
Requires:       python3dist(brotlicffi)
Requires:       python3dist(build)
Requires:       python3dist(cachecontrol)
Requires:       python3dist(cachetools)
Requires:       python3dist(calver)
Requires:       python3dist(certifi)
Requires:       python3dist(cffi)
Requires:       python3dist(changelog-chug)
Requires:       python3dist(channels)
Requires:       python3dist(channels-redis)
Requires:       python3dist(charset-normalizer)
Requires:       python3dist(cleo)
Requires:       python3dist(click)
Requires:       python3dist(coherent-licensed)
Requires:       python3dist(colorama)
Requires:       python3dist(constantly)
Requires:       python3dist(crashtest)
Requires:       python3dist(cryptography)
Requires:       python3dist(cython)
Requires:       python3dist(daphne)
Requires:       python3dist(dispatcherd)
Requires:       python3dist(distlib)
Requires:       python3dist(distro)
Requires:       python3dist(django)
Requires:       python3dist(django-ansible-base)
Requires:       python3dist(django-cors-headers)
Requires:       python3dist(django-crum)
Requires:       python3dist(django-extensions)
Requires:       python3dist(django-flags)
Requires:       python3dist(django-guid)
Requires:       python3dist(django-polymorphic)
Requires:       python3dist(django-solo)
Requires:       python3dist(djangorestframework)
Requires:       python3dist(djangorestframework-yaml)
Requires:       python3dist(docutils)
Requires:       python3dist(drf-spectacular)
Requires:       python3dist(dulwich)
Requires:       python3dist(dunamai)
Requires:       python3dist(durationpy)
Requires:       python3dist(dynaconf)
Requires:       python3dist(enum-compat)
Requires:       python3dist(exceptiongroup)
Requires:       python3dist(expandvars)
Requires:       python3dist(fastjsonschema)
Requires:       python3dist(filelock)
Requires:       python3dist(findpython)
Requires:       python3dist(flit-core)
Requires:       python3dist(flit-scm)
Requires:       python3dist(frozenlist)
Requires:       python3dist(gitdb)
Requires:       python3dist(gitpython)
Requires:       python3dist(googleapis-common-protos)
Requires:       python3dist(grpcio)
Requires:       python3dist(h11)
Requires:       python3dist(hatch-fancy-pypi-readme)
Requires:       python3dist(hatch-vcs)
Requires:       python3dist(hatchling)
Requires:       python3dist(hiredis)
Requires:       python3dist(httpcore)
Requires:       python3dist(httpcore2)
Requires:       python3dist(httpx)
Requires:       python3dist(httpx2)
Requires:       python3dist(httpx2-jsfetch)
Requires:       python3dist(hyperlink)
Requires:       python3dist(id)
Requires:       python3dist(idna)
Requires:       python3dist(importlib-metadata)
Requires:       python3dist(importlib-resources)
Requires:       python3dist(incremental)
Requires:       python3dist(inflection)
Requires:       python3dist(installer)
Requires:       python3dist(irc)
Requires:       python3dist(isodate)
Requires:       python3dist(jaraco-classes)
Requires:       python3dist(jaraco-collections)
Requires:       python3dist(jaraco-context)
Requires:       python3dist(jaraco-functools)
Requires:       python3dist(jaraco-logging)
Requires:       python3dist(jaraco-stream)
Requires:       python3dist(jaraco-text)
Requires:       python3dist(jeepney)
Requires:       python3dist(jinja2)
Requires:       python3dist(jmespath)
Requires:       python3dist(jq)
Requires:       python3dist(json-log-formatter)
Requires:       python3dist(jsonschema)
Requires:       python3dist(jsonschema-specifications)
Requires:       python3dist(keyring)
Requires:       python3dist(kubernetes)
Requires:       python3dist(lockfile)
Requires:       python3dist(logutils)
Requires:       python3dist(markdown)
Requires:       python3dist(markdown-it-py)
Requires:       python3dist(markupsafe)
Requires:       python3dist(maturin)
Requires:       python3dist(mdurl)
Requires:       python3dist(more-itertools)
Requires:       python3dist(msal)
Requires:       python3dist(msal-extensions)
Requires:       python3dist(msgpack)
Requires:       python3dist(msrest)
Requires:       python3dist(msrestazure)
Requires:       python3dist(multidict)
Requires:       python3dist(nh3)
Requires:       python3dist(ninja)
Requires:       python3dist(oauthlib)
Requires:       python3dist(opa-python-client)
Requires:       python3dist(openshift)
Requires:       python3dist(opentelemetry-api)
Requires:       python3dist(opentelemetry-exporter-otlp)
Requires:       python3dist(opentelemetry-exporter-otlp-proto-common)
Requires:       python3dist(opentelemetry-exporter-otlp-proto-grpc)
Requires:       python3dist(opentelemetry-exporter-otlp-proto-http)
Requires:       python3dist(opentelemetry-instrumentation)
Requires:       python3dist(opentelemetry-instrumentation-logging)
Requires:       python3dist(opentelemetry-proto)
Requires:       python3dist(opentelemetry-sdk)
Requires:       python3dist(opentelemetry-semantic-conventions)
Requires:       python3dist(packaging)
Requires:       python3dist(pathspec)
Requires:       python3dist(pbr)
Requires:       python3dist(pbs-installer)
Requires:       python3dist(pdm-backend)
Requires:       python3dist(pexpect)
Requires:       python3dist(pip)
Requires:       python3dist(pkgconfig)
Requires:       python3dist(pkginfo)
Requires:       python3dist(platformdirs)
Requires:       python3dist(pluggy)
Requires:       python3dist(poetry)
Requires:       python3dist(poetry-core)
Requires:       python3dist(prometheus-client)
Requires:       python3dist(propcache)
Requires:       python3dist(protobuf)
Requires:       python3dist(psutil)
Requires:       python3dist(psycopg)
Requires:       python3dist(ptyprocess)
Requires:       python3dist(puccinialin)
Requires:       python3dist(pyasn1)
Requires:       python3dist(pyasn1-modules)
Requires:       python3dist(pycares)
Requires:       python3dist(pycparser)
Requires:       python3dist(pygerduty)
Requires:       python3dist(pygithub)
Requires:       python3dist(pygments)
Requires:       python3dist(pyjwt)
Requires:       python3dist(pynacl)
Requires:       python3dist(pyopenssl)
Requires:       python3dist(pyparsing)
Requires:       python3dist(pyproject-hooks)
Requires:       python3dist(pytest-runner)
Requires:       python3dist(python-daemon)
Requires:       python3dist(python-dateutil)
Requires:       python3dist(python-discovery)
Requires:       python3dist(python-dsv-sdk)
Requires:       python3dist(python-string-utils)
Requires:       python3dist(python-tss-sdk)
Requires:       python3dist(pytz)
Requires:       python3dist(pywin32-ctypes)
Requires:       python3dist(pyyaml)
Requires:       python3dist(pyzstd)
Requires:       python3dist(rapidfuzz)
Requires:       python3dist(readme-renderer)
Requires:       python3dist(receptorctl)
Requires:       python3dist(redis)
Requires:       python3dist(referencing)
Requires:       python3dist(regex)
Requires:       python3dist(requests)
Requires:       python3dist(requests-oauthlib)
Requires:       python3dist(requests-toolbelt)
Requires:       python3dist(rfc3986)
Requires:       python3dist(rich)
Requires:       python3dist(rpds-py)
Requires:       python3dist(s3transfer)
Requires:       python3dist(scikit-build-core)
Requires:       python3dist(secretstorage)
Requires:       python3dist(semantic-version)
Requires:       python3dist(semver)
Requires:       python3dist(service-identity)
Requires:       python3dist(setuptools)
Requires:       python3dist(setuptools-rust)
Requires:       python3dist(setuptools-scm)
Requires:       python3dist(setuptools-twine)
Requires:       python3dist(shellingham)
Requires:       python3dist(six)
Requires:       python3dist(slack-sdk)
Requires:       python3dist(smmap)
Requires:       python3dist(sqlparse)
Requires:       python3dist(tempora)
Requires:       python3dist(tomli)
Requires:       python3dist(tomlkit)
Requires:       python3dist(tqdm)
Requires:       python3dist(trove-classifiers)
Requires:       python3dist(truststore)
Requires:       python3dist(twilio)
Requires:       python3dist(twine)
Requires:       python3dist(twisted)
Requires:       python3dist(txaio)
Requires:       python3dist(typing-extensions)
Requires:       python3dist(tzdata)
Requires:       python3dist(uritemplate)
Requires:       python3dist(urllib3)
Requires:       python3dist(uv-build)
Requires:       python3dist(uv-dynamic-versioning)
Requires:       python3dist(uwsgi)
Requires:       python3dist(uwsgitop)
Requires:       python3dist(versioneer)
Requires:       python3dist(virtualenv)
Requires:       python3dist(websocket-client)
Requires:       python3dist(wheel)
Requires:       python3dist(wrapt)
Requires:       python3dist(xattr)
Requires:       python3dist(yarl)
Requires:       python3dist(zipp)
Requires:       python3dist(zope-interface)
Requires:       python3dist(zstandard)
# ReqPM:project-requires-end

%description -n taap-core
The TAAP Python application based on AWX, its Django apps and the awx-manage command.

%if %{with_ui}
%package -n taap-ui
Provides:       awx-ui = %{reqpm_awx_version}-%{release}
Conflicts:      awx-ui
BuildArch:      noarch
Summary:        TAAP web user interface and static files
Requires:       taap-core = %{reqpm_awx_version}-%{release}

%description -n taap-ui
The TAAP-branded web user interface (ansible-ui) and the collected Django static files.
%endif

%package -n receptor
Version:        %{receptor_version}
Summary:        Receptor mesh networking service
License:        Apache-2.0

%description -n receptor
Receptor mesh networking service for AWX.

%prep
%autosetup -n %{name}-%{reqpm_awx_version}
tar -xzf %{SOURCE15}
# Remove development-only marker from packaged AWX
rm -f awx/devonly.py
tar -xzf %{SOURCE14}
echo '%{pyversion}' > VERSION

%generate_buildrequires
export SETUPTOOLS_SCM_PRETEND_VERSION=%{pyversion}
%pyproject_buildrequires

%build
pushd receptor-src
GOTOOLCHAIN=local GOPROXY=off CGO_ENABLED=0 go build -mod=vendor -buildvcs=false \
    -ldflags "-X github.com/ansible/receptor/internal/version.Version=%{receptor_version}" \
    -o receptor ./cmd/receptor-cl
popd
export SETUPTOOLS_SCM_PRETEND_VERSION=%{pyversion}
%if %{with_ui}
rm -rf awx/ui/src awx/ui/build
git clone --depth 1 %{ui_git_repo} awx/ui/src
git -C awx/ui/src fetch --depth 1 origin %{ui_git_ref}
git -C awx/ui/src checkout --detach FETCH_HEAD
python3 release-resources/brand_ui.py awx/ui/src
pushd awx/ui/src
if [ -f package-lock.json ]; then npm ci --no-audit --no-fund; else npm install --no-audit --no-fund; fi
PRODUCT=TAAP PUBLIC_PATH=/static/awx/ ROUTE_PREFIX=/ npm run build:awx
mv build/awx/index.html build/awx/index_awx.html
popd
cp -r awx/ui/src/build awx/ui/build
rm -rf awx/ui/src
%endif
%pyproject_wheel

%install
install -Dpm 0755 receptor-src/receptor %{buildroot}%{_bindir}/receptor
%pyproject_install
%pyproject_save_files awx
%py3_shebang_fix %{buildroot}%{python3_sitelib}/awx

%if %{with_ui}
mkdir -p %{buildroot}%{awx_home}/public/static
# AWX's default LOGGING writes to /var/log/tower, which does not exist in the
# build root; use a throwaway settings file that skips logging setup.
mkdir -p reqpm-build-settings.d
echo 'LOGGING_CONFIG = None' > reqpm-build-settings.py
AWX_SETTINGS_DIR=$PWD/reqpm-build-settings.d AWX_SETTINGS_FILE=$PWD/reqpm-build-settings.py \
AWX_MODE=defaults SKIP_SECRET_KEY_CHECK=yes SKIP_PG_VERSION_CHECK=yes \
AWX_SKIP_CREDENTIAL_TYPES_DISCOVER=yes \
AWX_STATIC_ROOT=%{buildroot}%{awx_home}/public/static \
PYTHONPATH=%{buildroot}%{python3_sitelib} \
  %{python3} %{buildroot}%{_bindir}/awx-manage collectstatic --noinput --clear
%endif

install -Dpm 0640 %{SOURCE1} %{buildroot}%{_sysconfdir}/tower/settings.py
install -Dpm 0644 %{SOURCE2} %{buildroot}%{_sysconfdir}/tower/uwsgi.ini
install -Dpm 0644 %{SOURCE3} %{buildroot}%{_sysconfdir}/nginx/conf.d/awx.conf
install -Dpm 0644 %{SOURCE4} %{buildroot}%{_sysconfdir}/receptor/receptor.conf
install -Dpm 0644 %{SOURCE5} %{buildroot}%{_unitdir}/taap-web.service
install -Dpm 0644 %{SOURCE6} %{buildroot}%{_unitdir}/taap-daphne.service
install -Dpm 0644 %{SOURCE7} %{buildroot}%{_unitdir}/taap-dispatcher.service
install -Dpm 0644 %{SOURCE8} %{buildroot}%{_unitdir}/taap-callback-receiver.service
install -Dpm 0644 %{SOURCE9} %{buildroot}%{_unitdir}/taap-wsrelay.service
install -Dpm 0644 %{SOURCE10} %{buildroot}%{_unitdir}/taap-ws-heartbeat.service
install -Dpm 0644 %{SOURCE11} %{buildroot}%{_unitdir}/taap-cache-clear.service
install -Dpm 0644 %{SOURCE12} %{buildroot}%{_unitdir}/taap-receptor.service
install -Dpm 0644 %{SOURCE13} %{buildroot}%{_unitdir}/taap.target
for unit in web daphne dispatcher callback-receiver wsrelay ws-heartbeat cache-clear receptor; do
    ln -s taap-${unit}.service %{buildroot}%{_unitdir}/awx-${unit}.service
done
ln -s taap.target %{buildroot}%{_unitdir}/awx.target
ln -s awx-manage %{buildroot}%{_bindir}/taap-manage
install -d %{buildroot}%{_sysconfdir}/tower/conf.d
install -d %{buildroot}%{awx_home}/projects
install -d %{buildroot}%{awx_home}/job_status
install -d %{buildroot}%{awx_home}/rsyslog
install -d %{buildroot}%{_localstatedir}/log/tower
ln -s tower %{buildroot}%{_sysconfdir}/taap
ln -s awx %{buildroot}%{_localstatedir}/lib/taap
ln -s tower %{buildroot}%{_localstatedir}/log/taap

%pre
getent group taap >/dev/null || groupadd -r taap
getent passwd taap >/dev/null || \
    useradd -r -g taap -d %{awx_home} -s /bin/bash -c "TAAP service account" taap

%post
%systemd_post taap-web.service taap-daphne.service taap-dispatcher.service taap-callback-receiver.service taap-wsrelay.service taap-ws-heartbeat.service taap-cache-clear.service taap-receptor.service taap.target
if [ ! -s %{_sysconfdir}/tower/SECRET_KEY ]; then
    (umask 077; head -c 48 /dev/urandom | base64 > %{_sysconfdir}/tower/SECRET_KEY)
    chown root:taap %{_sysconfdir}/tower/SECRET_KEY
    chmod 0640 %{_sysconfdir}/tower/SECRET_KEY
fi
if [ ! -f %{_sysconfdir}/nginx/awx.key ]; then
    openssl req -x509 -nodes -newkey rsa:4096 -days 3650 -subj "/CN=$(hostname)" \
        -keyout %{_sysconfdir}/nginx/awx.key -out %{_sysconfdir}/nginx/awx.crt >/dev/null 2>&1 || :
    chmod 0600 %{_sysconfdir}/nginx/awx.key 2>/dev/null || :
fi

%preun
%systemd_preun taap-web.service taap-daphne.service taap-dispatcher.service taap-callback-receiver.service taap-wsrelay.service taap-ws-heartbeat.service taap-cache-clear.service taap-receptor.service taap.target

%postun
%systemd_postun_with_restart taap-web.service taap-daphne.service taap-dispatcher.service taap-callback-receiver.service taap-wsrelay.service taap-ws-heartbeat.service taap-cache-clear.service taap-receptor.service taap.target

%files
%dir %{_sysconfdir}/tower
%dir %{_sysconfdir}/tower/conf.d
%attr(0640,root,taap) %config(noreplace) %{_sysconfdir}/tower/settings.py
%config(noreplace) %{_sysconfdir}/tower/uwsgi.ini
%config(noreplace) %{_sysconfdir}/nginx/conf.d/awx.conf
%dir %{_sysconfdir}/receptor
%config(noreplace) %{_sysconfdir}/receptor/receptor.conf
%{_unitdir}/awx-web.service
%{_unitdir}/awx-daphne.service
%{_unitdir}/awx-dispatcher.service
%{_unitdir}/awx-callback-receiver.service
%{_unitdir}/awx-wsrelay.service
%{_unitdir}/awx-ws-heartbeat.service
%{_unitdir}/awx-cache-clear.service
%{_unitdir}/awx-receptor.service
%{_unitdir}/awx.target
%{_unitdir}/taap-*.service
%{_unitdir}/taap.target
%{_sysconfdir}/taap
%{_localstatedir}/lib/taap
%{_localstatedir}/log/taap
%dir %attr(0751,taap,taap) %{awx_home}
%dir %attr(0750,taap,taap) %{awx_home}/projects
%dir %attr(0750,taap,taap) %{awx_home}/job_status
%dir %attr(0750,taap,taap) %{awx_home}/rsyslog
%dir %attr(0750,taap,taap) %{_localstatedir}/log/tower

%files -n taap-core -f %{pyproject_files}
%{_bindir}/awx-manage
%{_bindir}/taap-manage

%if %{with_ui}
%files -n taap-ui
%{awx_home}/public
%endif

%files -n receptor
%{_bindir}/receptor

%changelog
* Mon Nov 23 2026 ReqPM <reqpm@localhost> - 24.6.1^20261120gitf323b9a-1
- Release 24.6.1^20261120gitf323b9a built by ReqPM
