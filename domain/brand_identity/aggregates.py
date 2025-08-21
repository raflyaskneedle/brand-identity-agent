from dataclasses import dataclass, field
from .entities import BrandIdentity


@dataclass
class BrandIdentityAggregate:
    """Simple aggregate for brand identity with business rules"""
    workspace_org_id: str
    brand_identity: BrandIdentity = field(default_factory=BrandIdentity)

    def __init__(self, workspace_org_id: str) -> None:
        self.workspace_org_id = workspace_org_id
        self.brand_identity = BrandIdentity()

    def to_dict(self) -> dict:
        return asdict(self)
