#!/usr/bin/env python3
"""Record a fresh consumer graph while enforcing the two reviewed direct pins."""
import argparse
import hashlib
import json
from pathlib import Path


def pins_by_identity(lock, manifest_hash):
    if lock.get("version") != 3 or lock.get("originHash") != manifest_hash:
        raise ValueError("lock format or manifest origin does not match")
    pins = lock.get("pins")
    if not isinstance(pins, list) or not pins:
        raise ValueError("lock has no dependency pins")
    result = {}
    for pin in pins:
        identity = pin.get("identity")
        if not isinstance(identity, str) or not identity or identity in result:
            raise ValueError("missing or duplicate dependency identity")
        if not isinstance(pin.get("state"), dict) or not pin["state"].get("revision"):
            raise ValueError(f"missing revision for {identity}")
        result[identity] = pin
    return result


def compare(expected, generated, source_record, manifest_hash):
    old = pins_by_identity(expected, manifest_hash)
    new = pins_by_identity(generated, manifest_hash)
    for key in ("swift_liquid", "vapor"):
        source = source_record[key]
        actual = new.get(source["identity"])
        if not actual or actual.get("location") != source["repo"]:
            raise ValueError(f"direct source identity or location changed: {key}")
        state = actual["state"]
        if state.get("revision") != source["commit"]:
            raise ValueError(f"direct source revision changed: {key}")
        requirement = source["requirement"]
        if requirement["kind"] == "exactVersion" and state.get("version") != requirement["value"]:
            raise ValueError(f"direct source version changed: {key}")
    return {
        "expected_pin_count": len(old),
        "generated_pin_count": len(new),
        "changes": [
            {"identity": identity, "expected": old.get(identity), "generated": new.get(identity)}
            for identity in sorted(old.keys() | new.keys())
            if old.get(identity) != new.get(identity)
        ],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("expected", type=Path)
    parser.add_argument("generated", type=Path)
    parser.add_argument("--manifest", type=Path, default=Path("Package.swift"))
    parser.add_argument("--source-record", type=Path, default=Path("Documentation/References/ACTIVE_UPSTREAM_LOCK.json"))
    args = parser.parse_args()
    manifest_hash = hashlib.sha256(args.manifest.read_bytes()).hexdigest()
    data = [json.loads(path.read_text()) for path in (args.expected, args.generated, args.source_record)]
    print(json.dumps(compare(*data, manifest_hash), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
