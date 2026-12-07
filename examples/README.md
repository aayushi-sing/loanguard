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

| Request | Synthetic repayment history | Risk probability | Decision |
| --- | --- | ---: | --- |
| `flag.json` | Each status is 2 and payments are 100 against bills of 15,000. | 0.619498 | `flag` |
| `no_flag.json` | Each status is 0 and payments cover bills of 40,000. | 0.053190 | `no_flag` |
