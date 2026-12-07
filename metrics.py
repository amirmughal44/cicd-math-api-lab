"""Summarize k6 JSON for the GitHub Actions run page."""
import json
import os
from pathlib import Path


def main():
    rows = ["| Profile | Mean (ms) | p95 (ms) | Requests/s | Error rate |",
            "| --- | ---: | ---: | ---: | ---: |"]
    for path in sorted(Path("results").glob("*.json")):
        metrics = json.loads(path.read_text(encoding="utf-8"))["metrics"]
        timing = metrics["http_req_duration"]
        throughput = metrics["http_reqs"]["rate"]
        error_rate = metrics["http_req_failed"]["value"]
        rows.append(f"| {path.stem} | {timing['avg']:.2f} | {timing['p(95)']:.2f} | {throughput:.2f} | {error_rate:.2%} |")
    result = "\n".join(rows) + "\n"
    print(result, end="")
    if os.getenv("GITHUB_STEP_SUMMARY"):
        with Path(os.environ["GITHUB_STEP_SUMMARY"]).open("a",encoding="utf-8") as summary:
            summary.write(result)


if __name__ == "__main__":
    main()
