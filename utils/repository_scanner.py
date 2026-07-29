from pathlib import Path


class RepositoryScanner:

    def scan(self, repo_path: str):

        repo = Path(repo_path)

        result = {
            "framework": "Unknown",
            "specification": None,
            "openapi": None,
            "route_files": [],
            "schema_files": [],
            "model_files": [],
        }

        for file in repo.rglob("*"):

            if not file.is_file():
                continue

            name = file.name.lower()

            # ----------------------------
            # Detect OpenAPI Specification
            # ----------------------------

            if name in (
                "openapi.json",
                "swagger.json",
                "openapi.yaml",
                "swagger.yaml",
            ):

                result["openapi"] = str(file)
                result["specification"] = "OpenAPI"

            # ----------------------------
            # Detect Framework
            # ----------------------------

            if name == "requirements.txt":

                text = file.read_text(
                    encoding="utf-8",
                    errors="ignore"
                ).lower()

                if "fastapi" in text:
                    result["framework"] = "FastAPI"

                elif "flask" in text:
                    result["framework"] = "Flask"

            elif name == "pom.xml":

                result["framework"] = "Spring Boot"

            elif name == "package.json":

                text = file.read_text(
                    encoding="utf-8",
                    errors="ignore"
                ).lower()

                if "express" in text:
                    result["framework"] = "Express"

                elif "nestjs" in text:
                    result["framework"] = "NestJS"

        return result