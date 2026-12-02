import os, re, subprocess
uri = os.environ["MONGODB_URI"]
host = re.match(r"mongodb\+srv://[^@]+@([^/?]+)", uri).group(1)
for server in [None, "@8.8.8.8", "@1.1.1.1"]:
    args = ["dig", "+short"] + ([server] if server else [])
    r1 = subprocess.run(args + ["SRV", "_mongodb._tcp." + host], capture_output=True, text=True)
    r2 = subprocess.run(args + ["TXT", host], capture_output=True, text=True)
    print(server or "default", "SRV answers:", len(r1.stdout.strip().splitlines()), "TXT answers:", len(r2.stdout.strip().splitlines()))
