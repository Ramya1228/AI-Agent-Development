from dataclasses import dataclass, field
from typing import List, Dict, Optional


@dataclass
class APIParameter:
    name: str
    location: str
    required: bool
    data_type: str


@dataclass
class APIEndpointMetadata:
    path: str
    method: str

    summary: Optional[str] = None

    description: Optional[str] = None

    authentication: str = "None"

    parameters: List[APIParameter] = field(default_factory=list)

    request_body: Optional[Dict] = None

    response_body: Optional[Dict] = None

    status_codes: List[str] = field(default_factory=list)

    tags: List[str] = field(default_factory=list)