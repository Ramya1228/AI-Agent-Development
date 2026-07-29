import ast
import re
from pathlib import Path

from models.api_metadata import (
    APIEndpointMetadata,
    APIParameter,
)


HTTP_DECORATORS = {
    "get",
    "post",
    "put",
    "patch",
    "delete",
    "head",
    "options",
    "trace",
}

SKIP_PARTS = {
    ".git",
    ".venv",
    "venv",
    "node_modules",
    "__pycache__",
    "site-packages",
}

# Handler arguments that carry framework plumbing rather than API input
FRAMEWORK_TYPES = {
    "Request",
    "Response",
    "WebSocket",
    "BackgroundTasks",
    "UploadFile",
}

PATH_PARAMETER = re.compile(r"{([^}:]+)")

# Module-level collections that list routes deliberately left unauthenticated
PUBLIC_PATH_NAMES = ("PUBLIC", "EXEMPT", "WHITELIST", "UNPROTECTED")


class FastAPIParser:
    """
    Recover endpoint metadata from FastAPI source code.

    FastAPI builds its OpenAPI document at runtime, so a repository that
    never commits a spec file still describes every route in decorators.
    This reads those decorators statically, without importing or running
    the target project.
    """

    def parse(self, repo_path: str):
        repo = Path(repo_path)

        trees = []

        for file in self._python_files(repo):

            tree = self._safe_parse(file)

            if tree is not None:

                trees.append(tree)

        models = {}
        public_paths = set()
        global_auth = None

        for tree in trees:

            models.update(self._collect_models(tree))

            public_paths |= self._public_paths(tree)

            global_auth = self._middleware_auth(tree) or global_auth

        endpoints = []

        for tree in trees:

            endpoints.extend(
                self._collect_endpoints(
                    tree,
                    models,
                    global_auth,
                    public_paths,
                )
            )

        return endpoints

    def _python_files(self, repo: Path):
        for file in repo.rglob("*.py"):

            parts = {part.lower() for part in file.parts}

            if parts & SKIP_PARTS:
                continue

            yield file

    def _safe_parse(self, file: Path):
        try:
            return ast.parse(file.read_text(encoding="utf-8", errors="ignore"))

        except (SyntaxError, ValueError, OSError):
            return None

    def _collect_models(self, tree):
        """Map Pydantic model names to their annotated field types."""

        models = {}

        for node in ast.walk(tree):

            if not isinstance(node, ast.ClassDef):
                continue

            bases = {self._name_of(base) for base in node.bases}

            if "BaseModel" not in bases:
                continue

            fields = {}

            for statement in node.body:

                if isinstance(statement, ast.AnnAssign) and isinstance(
                    statement.target, ast.Name
                ):
                    fields[statement.target.id] = self._annotation(
                        statement.annotation
                    )

            models[node.name] = fields

        return models

    def _middleware_auth(self, tree):
        """Detect app-wide auth installed via add_middleware(...)."""

        for node in ast.walk(tree):

            if not isinstance(node, ast.Call):
                continue

            if not isinstance(node.func, ast.Attribute):
                continue

            if node.func.attr != "add_middleware":
                continue

            for argument in node.args:

                name = self._name_of(argument)

                if name and "auth" in name.lower():
                    return name

        return None

    def _public_paths(self, tree):
        """Routes a module explicitly exempts from authentication."""

        paths = set()

        for node in ast.walk(tree):

            if not isinstance(node, ast.Assign):
                continue

            names = [
                target.id
                for target in node.targets
                if isinstance(target, ast.Name)
            ]

            if not any(
                marker in name.upper()
                for name in names
                for marker in PUBLIC_PATH_NAMES
            ):
                continue

            if not isinstance(node.value, (ast.Set, ast.List, ast.Tuple)):
                continue

            for item in node.value.elts:

                value = self._constant(item)

                if isinstance(value, str) and value.startswith("/"):
                    paths.add(value)

        return paths

    def _router_prefixes(self, tree):
        """Map router variables to the prefix they were constructed with."""

        prefixes = {}

        for node in ast.walk(tree):

            if not isinstance(node, ast.Assign):
                continue

            if not isinstance(node.value, ast.Call):
                continue

            if self._name_of(node.value.func) != "APIRouter":
                continue

            prefix = ""

            for keyword in node.value.keywords:

                if keyword.arg == "prefix":
                    prefix = self._constant(keyword.value) or ""

            for target in node.targets:

                if isinstance(target, ast.Name):
                    prefixes[target.id] = prefix

        return prefixes

    def _collect_endpoints(self, tree, models, global_auth, public_paths):
        prefixes = self._router_prefixes(tree)

        endpoints = []

        for node in ast.walk(tree):

            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue

            for decorator in node.decorator_list:

                route = self._route(decorator, prefixes)

                if route:
                    endpoints.append(
                        self._build(
                            node,
                            route,
                            models,
                            global_auth,
                            public_paths,
                        )
                    )

        return endpoints

    def _route(self, decorator, prefixes):
        """Read a route decorator, or return None when it is not one."""

        if not isinstance(decorator, ast.Call):
            return None

        if not isinstance(decorator.func, ast.Attribute):
            return None

        holder = decorator.func.value

        if not isinstance(holder, ast.Name):
            return None

        method = decorator.func.attr.lower()

        if method not in HTTP_DECORATORS and method != "websocket":
            return None

        if not decorator.args:
            return None

        path = self._constant(decorator.args[0])

        # A leading slash is what separates a route from any other
        # single-argument decorator that happens to be named "get" or "post".
        if not isinstance(path, str) or not path.startswith("/"):
            return None

        keywords = {
            keyword.arg: keyword.value
            for keyword in decorator.keywords
            if keyword.arg
        }

        if self._constant(keywords.get("include_in_schema")) is False:
            return None

        return {
            "method": "WS" if method == "websocket" else method.upper(),
            "path": f"{prefixes.get(holder.id, '')}{path}",
            "keywords": keywords,
        }

    def _build(self, node, route, models, global_auth, public_paths):
        keywords = route["keywords"]

        docstring = ast.get_docstring(node) or ""

        summary = self._constant(keywords.get("summary"))

        if not summary and docstring:
            summary = docstring.strip().splitlines()[0].strip()

        endpoint = APIEndpointMetadata(
            path=route["path"],
            method=route["method"],
            summary=summary or None,
            description=docstring.strip() or None,
            authentication=self._auth(node, global_auth, route, public_paths),
            status_codes=self._status_codes(route, keywords),
            tags=self._tags(keywords.get("tags")),
        )

        endpoint.parameters = self._parameters(node, route["path"], models)
        endpoint.request_body = self._request_body(node, models)
        endpoint.response_body = self._response_body(keywords, models)

        return endpoint

    def _status_codes(self, route, keywords):
        if route["method"] == "WS":
            return []

        status = self._constant(keywords.get("status_code"))

        return [str(status or 200)]

    def _auth(self, node, global_auth, route, public_paths):
        """Per-route Depends/Security wins over app-wide middleware."""

        if route["path"] in public_paths:
            return "None"

        for default in self._defaults(node).values():

            if not isinstance(default, ast.Call):
                continue

            if self._name_of(default.func) not in {"Depends", "Security"}:
                continue

            if default.args:
                return self._name_of(default.args[0]) or "Depends"

            return "Depends"

        return global_auth or "None"

    def _defaults(self, node):
        """Map argument names to their default value nodes."""

        positional = list(node.args.posonlyargs) + list(node.args.args)

        defaults = list(node.args.defaults)

        mapping = {}

        if defaults:

            for argument, default in zip(positional[-len(defaults):], defaults):
                mapping[argument.arg] = default

        for argument, default in zip(node.args.kwonlyargs, node.args.kw_defaults):

            if default is not None:
                mapping[argument.arg] = default

        return mapping

    def _parameters(self, node, path, models):
        path_names = PATH_PARAMETER.findall(path)

        defaults = self._defaults(node)

        arguments = (
            list(node.args.posonlyargs)
            + list(node.args.args)
            + list(node.args.kwonlyargs)
        )

        parameters = []

        for argument in arguments:

            if argument.arg in {"self", "cls"}:
                continue

            data_type = self._annotation(argument.annotation)

            base = data_type.split("[")[0]

            if argument.arg in path_names:

                parameters.append(
                    APIParameter(
                        name=argument.arg,
                        location="path",
                        required=True,
                        data_type=data_type,
                    )
                )
                continue

            # Request bodies and framework objects are not parameters
            if base in FRAMEWORK_TYPES or base in models:
                continue

            parameters.append(
                APIParameter(
                    name=argument.arg,
                    location="query",
                    required=self._is_required(argument.arg, defaults),
                    data_type=data_type,
                )
            )

        named = {parameter.name for parameter in parameters}

        # Path placeholders that the handler does not bind by name
        for name in path_names:

            if name not in named:

                parameters.append(
                    APIParameter(
                        name=name,
                        location="path",
                        required=True,
                        data_type="string",
                    )
                )

        return parameters

    def _is_required(self, name, defaults):
        if name not in defaults:
            return True

        default = defaults[name]

        # Query(...) / Body(...) keeps the argument required
        if isinstance(default, ast.Call) and default.args:
            return self._constant(default.args[0]) is Ellipsis

        return self._constant(default) is Ellipsis

    def _request_body(self, node, models):
        arguments = (
            list(node.args.posonlyargs)
            + list(node.args.args)
            + list(node.args.kwonlyargs)
        )

        for argument in arguments:

            if argument.annotation is None:
                continue

            base = self._annotation(argument.annotation).split("[")[0]

            if base in models:
                return models[base] or {"$ref": base}

        return None

    def _response_body(self, keywords, models):
        annotation = keywords.get("response_model")

        if annotation is None:
            return None

        name = self._annotation(annotation)

        base = name.split("[")[0]

        if base in {"List", "list"} and "[" in name:

            inner = name[name.index("[") + 1:-1]

            return {
                "type": "array",
                "items": models.get(inner) or {"$ref": inner},
            }

        if base in models:
            return models[base] or {"$ref": base}

        return {"$ref": name}

    def _tags(self, node):
        if not isinstance(node, (ast.List, ast.Tuple)):
            return []

        return [
            item.value
            for item in node.elts
            if isinstance(item, ast.Constant) and isinstance(item.value, str)
        ]

    def _annotation(self, node):
        if node is None:
            return "object"

        if isinstance(node, ast.Name):
            return node.id

        if isinstance(node, ast.Attribute):
            return node.attr

        if isinstance(node, ast.Constant):
            return str(node.value) if node.value is not None else "object"

        if isinstance(node, ast.Subscript):
            return f"{self._annotation(node.value)}[{self._annotation(node.slice)}]"

        if isinstance(node, ast.Tuple):
            return ", ".join(self._annotation(item) for item in node.elts)

        # "X | None" keeps the meaningful half
        if isinstance(node, ast.BinOp):
            return self._annotation(node.left)

        return "object"

    def _name_of(self, node):
        if isinstance(node, ast.Name):
            return node.id

        if isinstance(node, ast.Attribute):
            return node.attr

        if isinstance(node, ast.Call):
            return self._name_of(node.func)

        return None

    def _constant(self, node):
        if isinstance(node, ast.Constant):
            return node.value

        return None
