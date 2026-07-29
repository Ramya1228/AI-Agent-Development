from pathlib import Path


OPENAPI_FILENAMES = {
    "openapi.json",
    "openapi.yaml",
    "openapi.yml",
    "swagger.json",
    "swagger.yaml",
    "swagger.yml",
}


class RepositoryScanner:
    """Scan a repository for API specs and framework signals."""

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

        if not repo.exists():
            raise FileNotFoundError(f"Repository path not found: {repo_path}")

        openapi_candidates = []

        for file in repo.rglob("*"):
            if not file.is_file():
                continue

            # Skip nested git / virtualenv noise
            parts = {p.lower() for p in file.parts}
            if parts & {".git", "node_modules", ".venv", "venv", "__pycache__"}:
                continue

            name = file.name.lower()

            if name in OPENAPI_FILENAMES:
                openapi_candidates.append(file)
                result["specification"] = "OpenAPI"

            if name.endswith((".json", ".yaml", ".yml")) and "openapi" in name:
                if file not in openapi_candidates:
                    openapi_candidates.append(file)
                    result["specification"] = "OpenAPI"

            if name == "requirements.txt":
                text = file.read_text(encoding="utf-8", errors="ignore").lower()
                if "fastapi" in text:
                    result["framework"] = "FastAPI"
                elif "flask" in text:
                    result["framework"] = "Flask"
                elif "django" in text:
                    result["framework"] = "Django"

            elif name == "pom.xml":
                text = file.read_text(encoding="utf-8", errors="ignore").lower()
                if "spring" in text:
                    result["framework"] = "Spring Boot"
                else:
                    result["framework"] = "Java"

            elif name == "package.json":
                text = file.read_text(encoding="utf-8", errors="ignore").lower()
                if "express" in text:
                    result["framework"] = "Express"
                elif "nestjs" in text or "@nestjs" in text:
                    result["framework"] = "NestJS"
                elif "koa" in text:
                    result["framework"] = "Koa"

            elif name == "go.mod":
                text = file.read_text(encoding="utf-8", errors="ignore").lower()
                if "gin-gonic" in text:
                    result["framework"] = "Gin"
                elif "echo" in text:
                    result["framework"] = "Echo"
                else:
                    result["framework"] = "Go"

        if openapi_candidates:
            # Prefer root-level / docs / openapi paths over deep nested copies
            openapi_candidates.sort(
                key=lambda p: (
                    len(p.relative_to(repo).parts),
                    0 if "openapi" in p.name.lower() else 1,
                    str(p).lower(),
                )
            )
            result["openapi"] = str(openapi_candidates[0])

        return result
