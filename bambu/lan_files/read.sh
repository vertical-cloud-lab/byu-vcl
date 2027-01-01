#!/bin/bash
# Read a Bambu Lab printer's stored files over the lab LAN, through a lab Pi.
#
#   bambu/lan_files/read.sh H2D list / 4 > /tmp/h2d/listing.txt
#   bambu/lan_files/read.sh H2D get '/cache/job.gcode.3mf' > /tmp/h2d/job.gcode.3mf
#   python3 -I bambu/lan_files/gcode3mf_temps.py /tmp/h2d/job.gcode.3mf
#
# PRINTER is the secret prefix: H2D or A1_MINI (uses <PREFIX>_IP, _ACCESS_CODE,
# _SERIAL). The Pi defaults to the CubXL Pi; set PI_USER_VAR / PI_HOST_VAR to the
# names of other variables to use another one. Secrets go over stdin only.
# Keep downloads under /tmp and never commit sliced files from the printer.
set -euo pipefail
P=${1:?printer prefix, e.g. H2D}; shift
ip_var=${P}_IP; code_var=${P}_ACCESS_CODE; ser_var=${P}_SERIAL
u_var=${PI_USER_VAR:-CUBXL_PI_USERNAME}; h_var=${PI_HOST_VAR:-CUBXL_PI_HOSTNAME}
B64=$(base64 -w0 "$(dirname "$0")/ftps_read.py")
printf '%s\n%s\n%s\n' "${!ip_var}" "${!code_var}" "${!ser_var:-}" |
  ssh -o BatchMode=yes -o ConnectTimeout=15 -o StrictHostKeyChecking=accept-new "${!u_var}@${!h_var}" \
    "python3 -c 'import sys,base64;exec(base64.b64decode(sys.argv[1]))' $B64 $(printf '%q ' "$@")"
