#!/usr/bin/env bash
# Validate a single-part .step file with the DFMGate REST API.
# Usage: DFMGATE_API_KEY=... ./analyze_step.sh part.step [processes] [profile]
#   processes: comma-separated, any of cnc_milling,cnc_turning,sheet_metal_laser,fdm_3d_print
#   profile:   economy | standard | precision
set -euo pipefail

FILE="${1:?Usage: $0 part.step [processes] [profile]}"
PROCESSES="${2:-cnc_milling,fdm_3d_print}"
PROFILE="${3:-standard}"
: "${DFMGATE_API_KEY:?Set DFMGATE_API_KEY (request one at https://dfmgate.com/#waitlist)}"

curl -sS --fail-with-body \
  -H "X-API-Key: ${DFMGATE_API_KEY}" \
  -F "file=@${FILE}" \
  -F "processes=${PROCESSES}" \
  -F "profile=${PROFILE}" \
  https://api.dfmgate.com/v1/validate
echo
