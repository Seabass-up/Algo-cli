# 0.20.5 Core CLI Release Scope

Candidate only. See the changelog for user-facing changes. The public build
contains the generic kernel and catalog interfaces, not personal catalogs,
credentials, memory data or private adapters. The signed native companion
and unfinished native authority bridge remain disabled. External M8/M9
items are not satisfied by the local suite.

Tool discovery is not authorization. This release does not enable arbitrary
shell execution with Continuum active or include a separate contained-shell
implementation.

The upgrade fixture uses the pinned published 0.20.4 wheel. The draft publisher
must accept only v0.20.5 and verify the exact source and assets. Require
the full local PR checks, the protected main run including managed-browser
evidence and platform checks, and the existing release approval, attestation
and trusted publishing gates. Check browser freshness again at qualification.

After publication, compare PyPI and immutable release assets, verify a clean
install, and run `algo-cli update` twice from an isolated 0.20.4 installation
with synthetic state. Do not infer public availability from a candidate wheel.
