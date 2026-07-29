import json

from models.api_metadata import (
    APIEndpointMetadata,
    APIParameter,
)


class OpenAPIParser:

    def resolve_schema(self, ref, schemas):

        if not ref:
            return None

        schema_name = ref.split("/")[-1]

        schema = schemas.get(schema_name)

        if not schema:
            return None

        properties = schema.get("properties", {})

        result = {}

        for key, value in properties.items():
            result[key] = value.get("type", "object")

        return result

    def parse(self, openapi_file: str):

        with open(openapi_file, "r", encoding="utf-8") as f:
            spec = json.load(f)

        schemas = spec.get(
            "components",
            {}
        ).get(
            "schemas",
            {}
        )

        endpoints = []

        paths = spec.get("paths", {})

        for path, operations in paths.items():

            for method, operation in operations.items():

                authentication = "None"

                if operation.get("security"):

                    authentication = list(
                        operation["security"][0].keys()
                    )[0]

                endpoint = APIEndpointMetadata(

                    path=path,

                    method=method.upper(),

                    summary=operation.get("summary"),

                    description=operation.get("description"),

                    authentication=authentication,

                    status_codes=list(
                        operation.get(
                            "responses",
                            {}
                        ).keys()
                    ),

                    tags=operation.get("tags", []),
                )

                # -----------------------------
                # Parameters
                # -----------------------------

                for parameter in operation.get(
                    "parameters",
                    []
                ):

                    endpoint.parameters.append(

                        APIParameter(

                            name=parameter.get("name"),

                            location=parameter.get("in"),

                            required=parameter.get(
                                "required",
                                False
                            ),

                            data_type=parameter.get(
                                "schema",
                                {}
                            ).get(
                                "type",
                                "object"
                            ),
                        )
                    )

                # -----------------------------
                # Request Body
                # -----------------------------

                request_body = operation.get("requestBody")

                if request_body:

                    content = request_body.get(
                        "content",
                        {}
                    )

                    app_json = content.get(
                        "application/json"
                    )

                    if app_json:

                        schema = app_json.get(
                            "schema",
                            {}
                        )

                        endpoint.request_body = self.resolve_schema(
                            schema.get("$ref"),
                            schemas,
                        )

                # -----------------------------
                # Response Body
                # -----------------------------

                responses = operation.get(
                    "responses",
                    {}
                )

                for status, response in responses.items():

                    content = response.get(
                        "content"
                    )

                    if not content:
                        continue

                    app_json = content.get(
                        "application/json"
                    )

                    if not app_json:
                        continue

                    schema = app_json.get(
                        "schema",
                        {}
                    )

                    endpoint.response_body = self.resolve_schema(
                        schema.get("$ref"),
                        schemas,
                    )

                endpoints.append(endpoint)

        return endpoints