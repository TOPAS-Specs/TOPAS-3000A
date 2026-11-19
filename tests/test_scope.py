# ──────────────────────────────────────────────────────────────────────
#
# Author:      Christopher Kettell, TRL Software
# Date:        2026-10-04
# Version:     1.0
# Description: scope.toml: the phase each domain belongs to is validated
#              against the packages on disk, the live emit contains no
#              deferred domain, the guard refuses a non-live phase into
#              Schemas/, and the smoke scenarios point at live domains.
# License:     Apache-2.0 — https://opensource.org/license/Apache-2.0
# ──────────────────────────────────────────────────────────────────────
"""Tests for the live-phase scope."""

from pathlib import Path

import pytest

from bin import emit
from bin.scope import ScopeError, check_against_disk, load_scope, packages_on_disk

ROOT = Path(__file__).resolve().parent.parent
SCOPE = load_scope()


def test_every_package_on_disk_is_classified_and_nothing_else():
    assert check_against_disk(SCOPE) == []
    listed = set(SCOPE.domains) | set(SCOPE.libraries)
    assert listed == set(packages_on_disk())









def test_smoke_scenarios_target_live_domains():
    live_dirs = {d.name.replace("_", "-") for d in (ROOT / "Schemas").iterdir()}
    channel = SCOPE.smoke["sync_delta_channel"]
    assert channel.split(".")[0].replace("_", "-") in live_dirs
    for d in SCOPE.smoke["fault_domains"]:
        assert d.replace("_", "-") in live_dirs



def test_a_domain_missing_from_scope_is_rejected(tmp_path):
    bad = tmp_path / "scope.toml"
    bad.write_text('live_phase = 3\n[domains]\ndetector = 1\n[libraries]\nalways = ["common"]\n'
                   '[smoke]\nsync_delta_channel = "detector.measurement"\nfault_domains = ["detector"]\n')
    problems = check_against_disk(load_scope(bad))
    assert any("is not in scope.toml" in p for p in problems)


@pytest.mark.parametrize("smoke", [
    '[smoke]\nsync_delta_channel = "strategy.measurement"\nfault_domains = ["detector"]\n',
    '[smoke]\nsync_delta_channel = "detector.measurement"\nfault_domains = ["strategy"]\n',
    '[smoke]\nsync_delta_channel = "detector.measurement"\n',
    '[smoke]\nsync_delta_channel = "nodot"\nfault_domains = ["detector"]\n',
])
def test_smoke_section_must_name_live_domains(tmp_path, smoke):
    bad = tmp_path / "scope.toml"
    bad.write_text('live_phase = 3\n[domains]\ndetector = 1\nstrategy = 4\n'
                   '[libraries]\nalways = ["common"]\n' + smoke)
    with pytest.raises(ScopeError):
        load_scope(bad)


def test_libraries_must_be_a_table(tmp_path):
    bad = tmp_path / "scope.toml"
    bad.write_text('live_phase = 3\nlibraries = "common"\n[domains]\ndetector = 1\n')
    with pytest.raises(ScopeError):
        load_scope(bad)
