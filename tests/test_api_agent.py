# from utils.repository_scanner import RepositoryScanner

# scanner = RepositoryScanner()

# repo = scanner.scan("demo_repo")

# print(repo)
# from builders.metadata_builder import MetadataBuilder
# from parsers.openapi_parser import OpenAPIParser

# parser = OpenAPIParser()

# apis = parser.parse("")

# print("\nDiscovered APIs\n")

# for api in apis:
#     print("--------------------------------")
#     print("Method :", api.method)
#     print("Path   :", api.path)
#     print("Summary:", api.summary)
#     print("Status :", api.status_codes)
#     print("Tags   :", api.tags)

#     if api.parameters:
#         print("Parameters:")
#         for p in api.parameters:
#             print(
#                 f"  {p.name} ({p.location}) -> {p.data_type}"
#             )
# from parsers.openapi_parser import OpenAPIParser
# from builders.metadata_builder import MetadataBuilder

# parser = OpenAPIParser()

# apis = parser.parse("demo_repo/openapi.json")

# builder = MetadataBuilder()

# metadata = builder.build(
#     repository_name="demo_repo",
#     framework="OpenAPI",
#     endpoints=apis,
# )

# builder.save(
#     metadata,
#     "output/api_metadata.json"
# )

# print(metadata)

# from agents.automation.api_explorer import APIExplorerAgent

# agent = APIExplorerAgent()

# metadata = agent.discover("https://github.com/Licenses-QualiZeal/playwright-mcp-agent.git")

# print("\nGenerated Metadata\n")

# print(metadata)

from agents.automation.api_explorer import APIExplorerAgent
from builders.metadata_builder import MetadataBuilder

agent = APIExplorerAgent()
builder = MetadataBuilder()

metadata = agent.discover(

    "https://github.com/Licenses-QualiZeal/playwright-mcp-agent.git"

)
builder.save(
    metadata,
    "output/api_metadata.json"
)

print(metadata)