# HTTP via system curl (Python SSL store fails on this machine; curl uses Windows cert store).
# For api.openalex.org, an API key is read from %USERPROFILE%\.openalex_key (or env OPENALEX_API_KEY) if present.
# The key is never printed or written to any log.
import subprocess, json, os

def _openalex_key():
    k = os.environ.get("OPENALEX_API_KEY", "").strip()
    if k:
        return k
    p = os.path.join(os.path.expanduser("~"), ".openalex_key")
    if os.path.exists(p):
        return open(p, encoding="utf-8-sig").read().strip()
    return ""

def has_openalex_key():
    return bool(_openalex_key())

def get_json(url, params):
    params = dict(params)
    if "api.openalex.org" in url:
        k = _openalex_key()
        if k:
            params["api_key"] = k
    cmd = ["curl", "-s", "-G", url, "--max-time", "90"]
    for k, v in params.items():
        cmd += ["--data-urlencode", f"{k}={v}"]
    out = subprocess.run(cmd, capture_output=True).stdout
    return json.loads(out.decode("utf-8"))
