#!/usr/bin/env python3
"""Read-only checks for this Microsoft 365 / GitHub Pages MTA-STS policy (standard library)."""
import argparse
import ipaddress
import pathlib
import re
import ssl
import subprocess
import sys
import urllib.request
import unittest

ROOT = pathlib.Path(__file__).resolve().parent
DOMAIN = "adriandylanwulf.de"
HOST = "mta-sts." + DOMAIN
PAGES_A = {"185.199.108.153", "185.199.109.153", "185.199.110.153", "185.199.111.153"}
PAGES_AAAA = {"2606:50c0:8000::153", "2606:50c0:8001::153", "2606:50c0:8002::153", "2606:50c0:8003::153"}
DISCOVERY = "v=STSv1; id=202701012100"
TLS_RPT = "v=TLSRPTv1; rua=mailto:8fc1085f@in.mailhardener.com"
URL = "https://" + HOST + "/.well-known/mta-sts.txt"
EXPECTED = {"version": "STSv1", "mode": "enforce", "max_age": "31536000"}
EXPECTED_MX = {"adriandylanwulf-de.c-v1.mx.microsoft"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def parse_policy(data):
    """Validate the concrete, intentionally strict single-MX project policy."""
    require(len(data) <= 65536, "Policy exceeds 64 KiB")
    text = data.decode("ascii")
    fields, mx = {}, set()
    for line in text.splitlines():
        require(bool(line.strip()), "Unexpected blank policy line")
        key, sep, value = line.partition(":")
        require(bool(sep and value.strip()), "Malformed policy line: " + line)
        value = value.strip()
        if key == "mx":
            host = value.lower().rstrip(".")
            require(re.fullmatch(r"[a-z0-9-]+(?:\.[a-z0-9-]+)+", host), "Invalid MX host")
            require(host not in mx, "Duplicate MX host")
            mx.add(host)
        else:
            require(key in EXPECTED and key not in fields, "Unexpected or duplicate field: " + key)
            fields[key] = value
    require(fields == EXPECTED, "Unexpected version/mode/max_age: " + repr(fields))
    require(mx == EXPECTED_MX, "Unexpected MX targets: " + repr(sorted(mx)))
    require(text.startswith("version: STSv1"), "Version must be the first line")
    return mx


def offline():
    policy = (ROOT / ".well-known" / "mta-sts.txt").read_bytes()
    parse_policy(policy)
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    examples = re.findall(r"^\x60\x60\x60text\s*\n(version: STSv1\n.*?)^\x60\x60\x60", readme,
                          flags=re.M | re.S)
    require(len(examples) == 1, "README must contain one concrete policy example")
    require(examples[0].splitlines() == policy.decode("ascii").splitlines(),
            "README example differs from policy file")
    require((ROOT / "CNAME").read_text(encoding="ascii").strip() == HOST, "CNAME differs from policy host")
    require((ROOT / ".nojekyll").is_file(), "Missing .nojekyll")
    for page in ("index.html", "404.html"):
        require(URL in (ROOT / page).read_text(encoding="utf-8"), page + " links to wrong policy URL")
    require(DISCOVERY in readme and TLS_RPT in readme, "README lacks current discovery/TLS-RPT values")
    require(all(addr in readme for addr in PAGES_A | PAGES_AAAA), "README lacks GitHub Pages addresses")
    print("PASS: syntax, expected Microsoft MX, README and GitHub Pages files")
    return policy


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError("Unexpected HTTP redirect: " + str(code))


def dig(*args):
    return subprocess.check_output(
        ["dig", "+short", "+time=5", "+tries=1", *args],
        text=True, timeout=12
    ).splitlines()


def live(local_policy):
    opener = urllib.request.build_opener(
        NoRedirect(), urllib.request.HTTPSHandler(context=ssl.create_default_context())
    )
    request = urllib.request.Request(URL, headers={"Cache-Control": "no-cache"})
    with opener.open(request, timeout=15) as response:
        require(response.status == 200 and response.geturl() == URL, "Wrong policy endpoint or status")
        require(response.headers.get_content_type() == "text/plain", "Policy is not text/plain")
        remote = response.read(65537)
    parse_policy(remote)
    require(remote == local_policy, "Live policy bytes differ from repository")
    # Query every authoritative nameserver to avoid stale recursive caches.
    nameservers = dig("NS", DOMAIN)
    require(bool(nameservers), "Could not resolve authoritative nameservers")
    for server in nameservers:
        prefix = ("@" + server,)
        mx = set()
        for line in dig(*prefix, "MX", DOMAIN):
            parts = line.split()
            require(len(parts) == 2 and parts[0] == "0", "Unexpected MX result: " + line)
            mx.add(parts[1].lower().rstrip("."))
        require(mx == EXPECTED_MX, server + ": Microsoft DNS MX differs: " + repr(sorted(mx)))
        for rrtype, expected in (("A", PAGES_A), ("AAAA", PAGES_AAAA)):
            addresses = {str(ipaddress.ip_address(line)) for line in dig(*prefix, rrtype, HOST)}
            require(addresses == expected, server + ": GitHub Pages " + rrtype + " differs: " + repr(sorted(addresses)))
        require(not dig(*prefix, "CNAME", HOST), server + ": unexpected CNAME")
        records = txt_records(dig(*prefix, "TXT", "_mta-sts." + DOMAIN), "v=STSv1")
        require(records == [DISCOVERY], server + ": MTA-STS discovery differs: " + repr(records))
        tls = txt_records(dig(*prefix, "TXT", "_smtp._tls." + DOMAIN), "v=TLSRPTv1")
        require(tls == [TLS_RPT], server + ": TLS-RPT destination differs: " + repr(tls))
        print("PASS: " + server + " Microsoft MX, GitHub Pages A/AAAA, MTA-STS ID and TLS-RPT")
    print("PASS: HTTPS 200, text/plain, identical bytes")


def txt_records(lines, version):
    """Join quoted chunks of each TXT RR, then select the versioned record."""
    records = ["".join(re.findall(r'"([^"]*)"', line)) for line in lines]
    return [record for record in records if record.startswith(version)]


class ValidatorTests(unittest.TestCase):
    def test_txt_records(self):
        self.assertEqual(txt_records(['"v=STSv1; " "id=202701012100"', '"v=spf1 -all"'], 'v=STSv1'), [DISCOVERY])

    def test_correct_policy(self):
        self.assertEqual(parse_policy((ROOT / ".well-known" / "mta-sts.txt").read_bytes()), EXPECTED_MX)

    def test_reject_wrong_policy(self):
        good = (ROOT / ".well-known" / "mta-sts.txt").read_bytes()
        for bad in (
            good.replace(b"enforce", b"testing"),
            good.replace(b"31536000", b"0"),
            good.replace(b"adriandylanwulf-de.c-v1.mx.microsoft", b"mx.example.invalid"),
            good.replace(b"version: STSv1\n", b""),
            good + b"mode: enforce\n",
            good + b"\n",
        ):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                parse_policy(bad)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Check public DNS and HTTPS, no mail sent")
    parser.add_argument("--self-test", action="store_true", help="Run negative and positive regression tests")
    args = parser.parse_args()
    try:
        policy = offline()
        if args.self_test:
            result = unittest.TextTestRunner(verbosity=2).run(
                unittest.defaultTestLoader.loadTestsFromTestCase(ValidatorTests)
            )
            if not result.wasSuccessful():
                return 1
        if args.live:
            live(policy)
    except (OSError, ValueError, UnicodeError, subprocess.SubprocessError) as exc:
        print("FAIL: " + str(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
