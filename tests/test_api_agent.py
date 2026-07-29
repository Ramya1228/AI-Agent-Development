"""
Run the API Explorer agent against a GitHub repo or local path.

Usage:
    python -m tests.test_api_agent
    python -m tests.test_api_agent https://github.com/owner/repo.git
    python -m tests.test_api_agent temp/demo_repo
"""

import sys

from agents.automation.api_explorer import APIExplorerAgent


# Default GitHub repo. Override with a CLI arg, e.g.:
#   python -m tests.test_api_agent temp/demo_repo
DEFAULT_TARGET = (
    "https://github.com/Licenses-QualiZeal/playwright-mcp-agent.git"
)


def main(target: str | None = None):
    repo = target or (sys.argv[1] if len(sys.argv) > 1 else DEFAULT_TARGET)

    agent = APIExplorerAgent(output_path="output/api_metadata.json")
    metadata = agent.discover(repo)

    print("\nGenerated Metadata (preview)")
    print(f"  endpoints : {metadata.get('total_endpoints', 0)}")
    print(f"  auth      : {metadata.get('authentication', [])}")
    print(f"  status    : {metadata.get('status', 'ok')}")

    return metadata


if __name__ == "__main__":
    main()
