# Sample requests

Start the API, then run these commands from the repository root. On Windows
PowerShell, use `curl.exe` if `curl` is an alias.

```sh
curl -sS http://127.0.0.1:8000/health
curl -sS -H "Content-Type: application/json" --data-binary "@examples/flag.json" http://127.0.0.1:8000/predict
curl -sS -H "Content-Type: application/json" --data-binary "@examples/no_flag.json" http://127.0.0.1:8000/predict
```

Both payloads are synthetic. The filenames describe the expected decisions
from the committed model and threshold.
