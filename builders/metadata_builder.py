import json
from pathlib import Path


class MetadataBuilder:

    def build(
    self,
    repository_name,
    framework,
    specification,
    endpoints,
):

        metadata = {

    "repository": repository_name,

    "framework": framework,

    "specification": specification,

    "total_endpoints": len(endpoints),

    "authentication": list(
        set(
            endpoint.authentication
            for endpoint in endpoints
        )
    ),

    "endpoints": []
}

        auth_methods = set()

        for endpoint in endpoints:

            auth_methods.add(endpoint.authentication)

            endpoint_json = {

    "method": endpoint.method,

    "path": endpoint.path,

    "summary": endpoint.summary,

    "description": endpoint.description,

    "authentication": endpoint.authentication,

    "parameters": [],

    "request_body": endpoint.request_body,

    "response_body": endpoint.response_body,

    "status_codes": endpoint.status_codes,

    "tags": endpoint.tags,
}

            for p in endpoint.parameters:

                endpoint_json["parameters"].append({
                    "name": p.name,
                    "location": p.location,
                    "type": p.data_type,
                    "required": p.required,
                    "request_body": endpoint.request_body,
                    "response_body": endpoint.response_body,
                })

            metadata["endpoints"].append(endpoint_json)

        metadata["authentication"] = list(auth_methods)

        return metadata


    def save(self, metadata, output_file):

        Path(output_file).parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with open(output_file, "w", encoding="utf-8") as f:

            json.dump(
                metadata,
                f,
                indent=4
            )

        print(f"\nMetadata saved to {output_file}")