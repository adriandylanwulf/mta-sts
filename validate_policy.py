#!/usr/bin/env python3
"""Read-only checks for this Cloudflare Pages MTA-STS policy (standard library)."""
import argparse
import json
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
PAGES_TARGET = "adriandylanwulf.pages.dev"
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
    # Keep the canonical policy on the static asset route, independently of Functions.
    routes = json.loads((ROOT / "public" / "_routes.json").read_text(encoding="utf-8"))
    require(routes == {"version": 1, "include": ["/*"], "exclude": ["/.well-known/mta-sts.txt"]},
            "Unexpected Pages Functions routing")
    headers = (ROOT / "public" / "_headers").read_text(encoding="utf-8")
    require(headers.startswith("/.well-known/mta-sts.txt\n") and
            "Content-Type: text/plain; charset=utf-8" in headers,
            "Missing canonical policy content type")
    build = (ROOT / "build-pages.sh").read_text(encoding="utf-8")
    require("cp .well-known/mta-sts.txt public/.well-known/mta-sts.txt" in build and
            "cmp .well-known/mta-sts.txt public/.well-known/mta-sts.txt" in build,
            "Build must copy and compare the original policy bytes")
    print("PASS: syntax, expected Microsoft MX, README and Pages files")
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
    mx = set()
    for line in dig("MX", DOMAIN):
        parts = line.split()
        require(len(parts) == 2 and parts[0].isdigit(), "Unexpected MX result: " + line)
        mx.add(parts[1].lower().rstrip("."))
    require(mx == EXPECTED_MX, "Public DNS MX targets differ from policy: " + repr(sorted(mx)))
    # Check authoritative CNAME, not an old recursive cache during migration.
    nameservers = dig("NS", DOMAIN)
    require(bool(nameservers), "Could not resolve authoritative nameservers")
    targets = {line.lower().rstrip(".") for line in dig("@" + nameservers[0], "CNAME", HOST)}
    require(targets == {PAGES_TARGET}, "Authoritative Pages CNAME differs: " + repr(sorted(targets)))
    # dig renders one TXT RR as quoted chunks, which must be joined without spaces.
    records = ["".join(re.findall(r'"([^"]*)"', line)) for line in dig("TXT", "_mta-sts." + DOMAIN)]
    records = [line for line in records if line.startswith("v=STSv1")]
    require(len(records) == 1, "Expected exactly one MTA-STS discovery record")
    match = re.fullmatch(r"v=STSv1;\s*id=([A-Za-z0-9]{1,32});?", records[0])
    require(match is not None, "Invalid MTA-STS TXT version or ID")
    print("PASS: HTTPS 200, text/plain, identical bytes, public MX match")
    print("PASS: authoritative Pages CNAME " + PAGES_TARGET)
    print("PASS: MTA-STS discovery ID " + match.group(1))


class ValidatorTests(unittest.TestCase):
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
