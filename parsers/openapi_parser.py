import json
from pathlib import Path

import yaml

from models.api_metadata import (
    APIEndpointMetadata,
    APIParameter,
)


HTTP_METHODS = {
    "get",
    "post",
    "put",
    "patch",
    "delete",
    "head",
    "options",
    "trace",
}


class OpenAPIParser:
    """Parse OpenAPI / Swagger specs into endpoint metadata."""

    def load_spec(self, openapi_file: str) -> dict:
        path = Path(openapi_file)

        with open(path, "r", encoding="utf-8") as f:
            if path.suffix.lower() in {".yaml", ".yml"}:
                return yaml.safe_load(f)

            return json.load(f)

    def resolve_schema(self, schema, schemas, depth=0):
        """Resolve $ref and inline schemas into a reusable field map."""

        if not schema or depth > 8:
            return None

        if "$ref" in schema:
            schema_name = schema["$ref"].split("/")[-1]
            resolved = schemas.get(schema_name)
            if not resolved:
                return {"$ref": schema_name}
            return self.resolve_schema(resolved, schemas, depth + 1)

        if "allOf" in schema:
            merged = {}
            for part in schema["allOf"]:
                resolved = self.resolve_schema(part, schemas, depth + 1) or {}
                if isinstance(resolved, dict):
                    merged.update(resolved)
            return merged or None

        schema_type = schema.get("type")

        if schema_type == "array":
            items = self.resolve_schema(
                schema.get("items", {}),
                schemas,
                depth + 1,
            )
            return {"type": "array", "items": items}

        if "properties" in schema:
            result = {}
            for key, value in schema.get("properties", {}).items():
                if "$ref" in value or "properties" in value or "allOf" in value:
                    result[key] = self.resolve_schema(value, schemas, depth + 1)
                elif value.get("type") == "array":
                    result[key] = self.resolve_schema(value, schemas, depth + 1)
                else:
                    result[key] = value.get("type", "object")
            return result

        if schema_type:
            return schema_type

        return None

    def extract_auth(self, operation, global_security):
        security = operation.get("security", global_security)

        if security is None:
            return "None"

        if security == []:
            return "None"

        if not security:
            return "None"

        return list(security[0].keys())[0]

    def extract_content_schema(self, content, schemas):
        if not content:
            return None

        for media_type in (
            "application/json",
            "application/xml",
            "multipart/form-data",
            "application/x-www-form-urlencoded",
            "*/*",
        ):
            media = content.get(media_type)
            if media and "schema" in media:
                return self.resolve_schema(media["schema"], schemas)

        # Fallback: first media type that has a schema
        for media in content.values():
            if isinstance(media, dict) and "schema" in media:
                return self.resolve_schema(media["schema"], schemas)

        return None

    def parse_parameters(self, parameters, schemas):
        parsed = []

        for parameter in parameters or []:
            if "$ref" in parameter:
                continue

            schema = parameter.get("schema", {})
            data_type = schema.get("type")

            if not data_type and "$ref" in schema:
                data_type = schema["$ref"].split("/")[-1]
            elif not data_type:
                data_type = "object"

            parsed.append(
                APIParameter(
                    name=parameter.get("name"),
                    location=parameter.get("in"),
                    required=parameter.get("required", False),
                    data_type=data_type,
                )
            )

        return parsed

    def parse(self, openapi_file: str):
        spec = self.load_spec(openapi_file)

        schemas = spec.get("components", {}).get("schemas", {})
        # Swagger 2.0 stores models under "definitions"
        if not schemas:
            schemas = spec.get("definitions", {})

        global_security = spec.get("security")
        endpoints = []

        for path, path_item in (spec.get("paths") or {}).items():
            if not isinstance(path_item, dict):
                continue

            shared_parameters = path_item.get("parameters", [])

            for method, operation in path_item.items():
                if method.lower() not in HTTP_METHODS:
                    continue

                if not isinstance(operation, dict):
                    continue

                endpoint = APIEndpointMetadata(
                    path=path,
                    method=method.upper(),
                    summary=operation.get("summary"),
                    description=operation.get("description"),
                    authentication=self.extract_auth(
                        operation,
                        global_security,
                    ),
                    status_codes=list(
                        (operation.get("responses") or {}).keys()
                    ),
                    tags=operation.get("tags", []),
                )

                combined_params = list(shared_parameters) + list(
                    operation.get("parameters", [])
                )
                endpoint.parameters = self.parse_parameters(
                    combined_params,
                    schemas,
                )

                request_body = operation.get("requestBody")
                if request_body:
                    endpoint.request_body = self.extract_content_schema(
                        request_body.get("content", {}),
                        schemas,
                    )
                else:
                    # Swagger 2.0 body parameter
                    for parameter in combined_params:
                        if parameter.get("in") == "body":
                            endpoint.request_body = self.resolve_schema(
                                parameter.get("schema", {}),
                                schemas,
                            )
                            break

                responses = operation.get("responses") or {}
                for status in sorted(responses.keys()):
                    response = responses[status] or {}
                    content = response.get("content")
                    if content:
                        endpoint.response_body = self.extract_content_schema(
                            content,
                            schemas,
                        )
                        break

                    # Swagger 2.0 response schema
                    if "schema" in response:
                        endpoint.response_body = self.resolve_schema(
                            response["schema"],
                            schemas,
                        )
                        break

                endpoints.append(endpoint)

        return endpoints
