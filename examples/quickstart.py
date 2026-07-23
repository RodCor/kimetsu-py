"""Minimal Kimetsu SDK example. Run against a live kimetsu-remote:

    KIMETSU_REMOTE_URL=https://brain.example.com \
    KIMETSU_REMOTE_TOKEN=tok_... \
    KIMETSU_REMOTE_REPO=web \
    python examples/quickstart.py
"""
from __future__ import annotations

from kimetsu import KimetsuClient


def main() -> None:
    # base_url/token/repo fall back to KIMETSU_REMOTE_* env vars.
    client = KimetsuClient()
    client.record("Example lesson from the quickstart", tags=["example"])
    ctx = client.context("what did the quickstart record?", tags=["example"])
    print("capsules:", ctx.capsules)
    hits = client.memory.search("quickstart")
    print("search:", hits)
    client.close()


if __name__ == "__main__":
    main()
