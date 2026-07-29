from pathlib import Path

from utils.repository_scanner import RepositoryScanner
from parsers.openapi_parser import OpenAPIParser
from parsers.fastapi_parser import FastAPIParser
from builders.metadata_builder import MetadataBuilder
from utils.github_cloner import GitHubCloner


class APIExplorerAgent:
    """
    Discovers API endpoints, request/response models, and authentication
    methods from a GitHub repository (or local path), then generates
    reusable API metadata for automation.
    """

    def __init__(self, output_path: str = "output/api_metadata.json"):
        self.cloner = GitHubCloner()
        self.scanner = RepositoryScanner()
        self.parser = OpenAPIParser()
        self.source_parser = FastAPIParser()
        self.builder = MetadataBuilder()
        self.output_path = output_path

    def _is_github_url(self, value: str) -> bool:
        value = value.strip().lower()
        return value.startswith("https://github.com/") or value.startswith(
            "git@github.com:"
        )

    def discover(self, repo_input: str, save: bool = True):
        source = repo_input.strip()
        repo_path = source

        # 1. Clone GitHub repo when needed
        if self._is_github_url(source):
            print(f"\n=== API Explorer ===")
            print(f"Input : {source}")
            repo_path = self.cloner.clone(source)
        else:
            print(f"\n=== API Explorer ===")
            print(f"Input : local path -> {source}")

        # 2. Scan repository for OpenAPI / framework signals
        print("Scanning repository...")
        repo_info = self.scanner.scan(repo_path)

        repository_name = Path(repo_path).name

        if not repo_info["openapi"]:
            print("OpenAPI/Swagger specification not found.")
            print(f"Detected Framework : {repo_info['framework']}")

            # Frameworks that serve their spec at runtime still declare every
            # route in source, so read the decorators instead.
            print("Reading routes from source...")
            endpoints = self.source_parser.parse(repo_path)

            if endpoints:
                metadata = self.builder.build(
                    repository_name=repository_name,
                    framework=repo_info["framework"],
                    specification="Source (FastAPI decorators)",
                    endpoints=endpoints,
                    source=source,
                    openapi_file=None,
                )

                self._print_summary(metadata)

                if save:
                    self.builder.save(metadata, self.output_path)

                return metadata

            print("No routes found in source.")

            metadata = {
                "repository": repository_name,
                "source": source,
                "framework": repo_info["framework"],
                "specification": repo_info["specification"],
                "openapi_file": None,
                "total_endpoints": 0,
                "authentication": [],
                "endpoints": [],
                "status": "OpenAPI specification not found.",
            }

            if save:
                self.builder.save(metadata, self.output_path)

            return metadata

        print(f"Found specification : {repo_info['openapi']}")
        print(f"Detected Framework  : {repo_info['framework']}")

        # 3. Parse endpoints, models, auth
        print("Parsing API specification...")
        endpoints = self.parser.parse(repo_info["openapi"])

        # 4. Build reusable metadata
        metadata = self.builder.build(
            repository_name=repository_name,
            framework=repo_info["framework"],
            specification=repo_info["specification"],
            endpoints=endpoints,
            source=source,
            openapi_file=repo_info["openapi"],
        )

        self._print_summary(metadata)

        # 5. Persist for downstream automation agents
        if save:
            self.builder.save(metadata, self.output_path)

        return metadata

    def _print_summary(self, metadata: dict):
        print("\n--- Discovery Summary ---")
        print(f"Repository     : {metadata['repository']}")
        print(f"Framework      : {metadata['framework']}")
        print(f"Specification  : {metadata['specification']}")
        print(f"Total endpoints: {metadata['total_endpoints']}")
        print(f"Auth methods   : {', '.join(metadata['authentication']) or 'None'}")

        print("\nEndpoints:")
        for endpoint in metadata["endpoints"]:
            auth = endpoint["authentication"]
            print(
                f"  {endpoint['method']:<7} {endpoint['path']}"
                f"  [{auth}]"
            )
            if endpoint.get("summary"):
                print(f"           {endpoint['summary']}")
