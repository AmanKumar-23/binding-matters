# AI-BEGIN A-025
"""Every protocol the harness can run: the baseline and generic variants of hybrid.py (A-013) and
the four published designs (Step 29), each with binding on and off.

Names: <design>_<on|off>. Which variant follows the paper is in DesignConfig.published and in
bench/protocols/DESIGNS.md:
  muckle_sharp_off  Muckle#, Section 4 version (published);  muckle_sharp_on  Muckle#+B (mine)
  muckle_pp_off / muckle_pp_on    Muckle++-style (adapted to ETSI 014; neither is the paper's)
  hovelmanns_on (published) / hovelmanns_off
  ch_on (published) / ch_off      Clermont & Henrich
"""
from __future__ import annotations

from ..kme.client import KMEClient
from . import clermont_henrich, hovelmanns, hybrid, muckle_pp, muckle_sharp
from .framework import DIRECTORY, DesignConfig, Directory, run_design
from .hybrid import Result

MODULES = {"muckle_sharp": muckle_sharp, "muckle_pp": muckle_pp,
           "hovelmanns": hovelmanns, "clermont_henrich": clermont_henrich}

DESIGNS: dict[str, DesignConfig] = {
    "muckle_sharp_off": DesignConfig("muckle_sharp_off", "muckle_sharp", bind=False, published=True),
    "muckle_sharp_on": DesignConfig("muckle_sharp_on", "muckle_sharp", bind=True, published=False),
    "muckle_pp_off": DesignConfig("muckle_pp_off", "muckle_pp", bind=False, published=False),
    "muckle_pp_on": DesignConfig("muckle_pp_on", "muckle_pp", bind=True, published=False),
    "hovelmanns_off": DesignConfig("hovelmanns_off", "hovelmanns", bind=False, published=False, qkd_bits=512),
    "hovelmanns_on": DesignConfig("hovelmanns_on", "hovelmanns", bind=True, published=True, qkd_bits=512),
    "ch_off": DesignConfig("ch_off", "clermont_henrich", bind=False, published=False),
    "ch_on": DesignConfig("ch_on", "clermont_henrich", bind=True, published=True),
}
PROTOCOLS = {**hybrid.PROTOCOLS, **DESIGNS}
# E1 (methodology, Section 4): the baseline plus four designs with binding off and on
E1_PROTOCOLS = ["baseline"] + [f"{d}_{b}" for d in ("muckle_sharp", "muckle_pp", "hovelmanns", "ch")
                               for b in ("off", "on")]


def describe(name: str) -> tuple[str, str]:
    """(design, binding) for the CSV."""
    if name in hybrid.PROTOCOLS:
        return hybrid.describe(name)
    cfg = DESIGNS[name]
    return cfg.design, "on" if cfg.bind else "off"


def parties(name: str, alice_kme: KMEClient | None, bob_kme: KMEClient | None,
            alice_id: str = "SAE_A", bob_id: str = "SAE_B", directory: Directory = DIRECTORY):
    """A fresh initiator and responder of a design, for tests and attack demos."""
    cfg = DESIGNS[name]
    mod = MODULES[cfg.design]
    directory.prepare(cfg.design, alice_id, bob_id)
    return (mod.Initiator(cfg, alice_id, bob_id, alice_kme, directory),
            mod.Responder(cfg, bob_id, alice_id, bob_kme, directory))


def run_handshake(name: str, alice_kme: KMEClient | None, bob_kme: KMEClient | None,
                  alice_id: str = "SAE_A", bob_id: str = "SAE_B") -> Result:
    if name in hybrid.PROTOCOLS:
        return hybrid.run_handshake(name, alice_kme, bob_kme, alice_id, bob_id)
    cfg = DESIGNS[name]
    mod = MODULES[cfg.design]
    return run_design(cfg, mod.Initiator, mod.Responder, alice_kme, bob_kme, alice_id, bob_id)
# AI-END A-025
