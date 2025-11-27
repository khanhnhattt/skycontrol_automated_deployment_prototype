from __future__ import annotations

from enum import Enum
from typing import Annotated, Dict, List, Literal, Optional, Union

from pydantic import BaseModel, Field, conint


class Provider(str, Enum):
    aws = "aws"
    azure = "azure"
    gcp = "gcp"


class ResourceType(str, Enum):
    compute_instance = "compute.instance"
    network_firewall_rule = "network.firewall_rule"
    database_sql_instance = "database.sql_instance"


class Metadata(BaseModel):
    app: Optional[str] = None
    tier: Optional[str] = None


class ComputeInstanceParameters(BaseModel):
    size: str
    os: str
    disk_size_gb: conint(gt=0) = Field(..., description="Root disk size in GB")


class FirewallRuleParameters(BaseModel):
    allow_ports: List[conint(gt=0, lt=65536)]
    source: str


class SqlInstanceParameters(BaseModel):
    engine: str
    engine_version: str
    size: str
    storage_gb: conint(gt=0) = Field(..., description="Allocated storage size in GB")
    publicly_accessible: bool = False
    username: str
    password: str


class BaseResource(BaseModel):
    id: str
    type: ResourceType
    provider: Provider
    region: Optional[str] = None
    metadata: Optional[Metadata] = None


class ComputeInstanceResource(BaseResource):
    type: Literal[ResourceType.compute_instance] = Field(
        ResourceType.compute_instance, frozen=True
    )
    region: str
    parameters: ComputeInstanceParameters


class NetworkFirewallRuleResource(BaseResource):
    type: Literal[ResourceType.network_firewall_rule] = Field(
        ResourceType.network_firewall_rule, frozen=True
    )
    parameters: FirewallRuleParameters


class SqlInstanceResource(BaseResource):
    type: Literal[ResourceType.database_sql_instance] = Field(
        ResourceType.database_sql_instance, frozen=True
    )
    region: str
    parameters: SqlInstanceParameters


Resource = Annotated[
    Union[ComputeInstanceResource, NetworkFirewallRuleResource, SqlInstanceResource],
    Field(discriminator="type"),
]


class DeploymentConfig(BaseModel):
    deployment_id: str
    resources: List[Resource]


