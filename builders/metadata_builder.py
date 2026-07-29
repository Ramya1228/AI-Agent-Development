import json
from pathlib import Path


class MetadataBuilder:
    """Build reusable API metadata JSON for automation agents."""

    def build(
        self,
        repository_name,
        framework,
        specification,
        endpoints,
        source=None,
        openapi_file=None,
    ):
        auth_methods = sorted(
            {
                endpoint.authentication
                for endpoint in endpoints
                if endpoint.authentication
            }
        )

        metadata = {
            "repository": repository_name,
            "source": source,
            "framework": framework,
            "specification": specification,
            "openapi_file": openapi_file,
            "total_endpoints": len(endpoints),
            "authentication": auth_methods,
            "endpoints": [],
        }

        for endpoint in endpoints:
            endpoint_json = {
                "method": endpoint.method,
                "path": endpoint.path,
                "summary": endpoint.summary,
                "description": endpoint.description,
                "authentication": endpoint.authentication,
                "parameters": [
                    {
                        "name": p.name,
                        "location": p.location,
                        "type": p.data_type,
                        "required": p.required,
                    }
                    for p in endpoint.parameters
                ],
                "request_body": endpoint.request_body,
                "response_body": endpoint.response_body,
                "status_codes": endpoint.status_codes,
                "tags": endpoint.tags,
            }

            metadata["endpoints"].append(endpoint_json)

        return metadata

    def save(self, metadata, output_file):
        Path(output_file).parent.mkdir(parents=True, exist_ok=True)

        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(metadata, f, indent=4)

        print(f"\nMetadata saved to {output_file}")
        return output_file
