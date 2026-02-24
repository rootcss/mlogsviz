# Demo Assets

This project includes synthetic demo artifacts with no production or user data:

- `demo/demo.log`: fully synthetic MongoDB-style log lines with randomized values and shapes.
- `demo/demo-report.html`: static report generated from `demo/demo.log`.

Regenerate demo report:

```bash
uv run mlogviz demo/demo.log --no-open --output demo/demo-report.html
```

UI change rule:

- Whenever `mlogviz/report.py` changes, regenerate `demo/demo-report.html` in the same change.
