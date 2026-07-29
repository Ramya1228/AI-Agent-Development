from pathlib import Path

from utils.repository_scanner import RepositoryScanner
from parsers.openapi_parser import OpenAPIParser
from builders.metadata_builder import MetadataBuilder
from utils.github_cloner import GitHubCloner


class APIExplorerAgent:

    def __init__(self):

        self.cloner = GitHubCloner()
        self.scanner = RepositoryScanner()
        self.parser = OpenAPIParser()
        self.builder = MetadataBuilder()
        
    def discover(self, repo_path: str):

    # If the input is a GitHub URL, clone it first
        if repo_path.startswith("https://github.com/"):
            repo_path = self.cloner.clone(repo_path)

        # Scan the repository
        repo_info = self.scanner.scan(repo_path)

        # If no OpenAPI specification is found
        if not repo_info["openapi"]:

            print("OpenAPI/Swagger specification not found.")
            print(f"Detected Framework : {repo_info['framework']}")

            return {
                "repository": Path(repo_path).name,
                "framework": repo_info["framework"],
                "specification": repo_info["specification"],
                "status": "OpenAPI specification not found."
            }

        # Parse the OpenAPI specification
        apis = self.parser.parse(repo_info["openapi"])

        # Build metadata
        metadata = self.builder.build(
            repository_name=Path(repo_path).name,
            framework=repo_info["framework"],
            specification=repo_info["specification"],
            endpoints=apis,
        )

        # Save metadata
        output_path = "output/api_metadata.json"
        self.builder.save(metadata, output_path)

        return metadata

            