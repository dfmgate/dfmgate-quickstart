"""Validate a single-part .step file with the DFMGate REST API.

Usage:
    pip install requests
    export DFMGATE_API_KEY=...   # request one at https://dfmgate.com/#waitlist
    python analyze_step.py part.step --processes cnc_milling,fdm_3d_print --profile standard
"""
import argparse
import json
import os
import sys

import requests

API_URL = "https://api.dfmgate.com/v1/validate"
PROCESSES = {"cnc_milling", "cnc_turning", "sheet_metal_laser", "fdm_3d_print"}
PROFILES = {"economy", "standard", "precision"}


def main() -> int:
    parser = argparse.ArgumentParser(description="DFMGate .step DFM validation")
    parser.add_argument("file", help="Path to a single-part .step file")
    parser.add_argument("--processes", default="cnc_milling,fdm_3d_print")
    parser.add_argument("--profile", default="standard", choices=sorted(PROFILES))
    args = parser.parse_args()

    api_key = os.environ.get("DFMGATE_API_KEY")
    if not api_key:
        sys.exit("Set DFMGATE_API_KEY (request one at https://dfmgate.com/#waitlist)")

    unknown = set(args.processes.split(",")) - PROCESSES
    if unknown:
        sys.exit(f"Unknown process(es): {', '.join(sorted(unknown))}")

    with open(args.file, "rb") as fh:
        response = requests.post(
            API_URL,
            headers={"X-API-Key": api_key},
            files={"file": (os.path.basename(args.file), fh, "application/step")},
            data={"processes": args.processes, "profile": args.profile},
            timeout=120,
        )

    try:
        payload = response.json()
    except ValueError:
        payload = {"status_code": response.status_code, "body": response.text}

    print(json.dumps(payload, indent=2))
    return 0 if response.ok else 1


if __name__ == "__main__":
    sys.exit(main())
