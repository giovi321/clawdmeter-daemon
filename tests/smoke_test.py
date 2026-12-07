"""Smoke tests for clawdmeter-daemon, run by CI on Windows, macOS and Linux.

No Claude account, serial device or SmallTV is needed:
  - the module imports without starting anything, and --help parses
  - mDNS discovery finds a SmallTV-like `_clawdmeter._tcp` service that this
    test advertises itself, through the same zeroconf calls the daemon uses,
    so a zeroconf release that changes those calls fails here

    python tests/smoke_test.py
"""
import socket
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import clawdmeter_daemon as daemon  # noqa: E402


def test_help() -> None:
    out = subprocess.run([sys.executable, str(ROOT / "clawdmeter_daemon.py"), "--help"],
                         capture_output=True, text=True, timeout=60)
    assert out.returncode == 0, out.stderr
    assert "--push" in out.stdout and "--serve" in out.stdout, out.stdout
    print("help: ok")


def test_discovery() -> None:
    from zeroconf import ServiceInfo, Zeroconf
    advertiser = Zeroconf(interfaces=["127.0.0.1"])
    info = ServiceInfo(
        daemon.Discovery.SERVICE,
        "smoke-test." + daemon.Discovery.SERVICE,
        addresses=[socket.inet_aton("127.0.0.1")],
        port=8080,
        properties={"path": "/api/usage"},
        server="smoke-test.local.",
    )
    advertiser.register_service(info)
    found = daemon.Discovery()
    try:
        assert found.start(), "zeroconf is not installed"
        want = "http://127.0.0.1:8080/api/usage"
        deadline = time.monotonic() + 20
        while time.monotonic() < deadline and want not in found.urls():
            time.sleep(0.2)
        assert want in found.urls(), f"discovery found {found.urls()}, expected {want}"
    finally:
        found.stop()
        advertiser.unregister_service(info)
        advertiser.close()
    print("discovery: ok")


if __name__ == "__main__":
    test_help()
    test_discovery()
    print("smoke tests passed")
