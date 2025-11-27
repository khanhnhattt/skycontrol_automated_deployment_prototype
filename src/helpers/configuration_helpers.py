from __future__ import annotations

import json
from typing import Any, Dict, List, Tuple

from models import (
    ComputeInstanceResource,
    DeploymentConfig,
    NetworkFirewallRuleResource,
    Provider,
    ResourceType,
    SqlInstanceResource,
)

MODULE_SOURCE_MAP: Dict[Tuple[ResourceType, Provider], str] = {
    (ResourceType.compute_instance, Provider.aws): "terraform/aws/compute_instance",
    (ResourceType.compute_instance, Provider.gcp): "terraform/gcp/compute_instance",
    (
        ResourceType.network_firewall_rule,
        Provider.aws,
    ): "terraform/aws/network_firewall_rule",
    (
        ResourceType.database_sql_instance,
        Provider.aws,
    ): "terraform/aws/database_sql_instance",
}


def parse_deployment_config(raw: str | Dict[str, Any]) -> DeploymentConfig:
    """
    Parse and validate an incoming deployment JSON payload into a DeploymentConfig.

    :param raw: JSON string or already-deserialized dict containing the deployment request.
    :return: DeploymentConfig instance validated by Pydantic models.
    """
    if isinstance(raw, str):
        payload = json.loads(raw)
    else:
        payload = raw

    return DeploymentConfig.model_validate(payload)


def _get_module_source(resource_type: ResourceType, provider: Provider) -> str:
    """
    Resolve the Terraform module source path for a given abstract resource and provider.

    Falls back to a convention-based path if there is no explicit mapping.
    """
    key = (resource_type, provider)
    if key in MODULE_SOURCE_MAP:
        return MODULE_SOURCE_MAP[key]

    # Fallback convention: terraform/{provider}/{resource_type_with_dot_replaced}
    normalized_type = resource_type.value.replace(".", "_")
    return f"terraform/{provider.value}/{normalized_type}"


def build_terraform_spec(config: DeploymentConfig) -> Dict[str, Any]:
    """
    Transform a validated DeploymentConfig into a Terraform-friendly specification.

    This does NOT execute Terraform; it only returns a structured representation
    that could be used to render main.tf, variables.tf, etc.
    """
    modules: List[Dict[str, Any]] = []

    for resource in config.resources:
        module_source = _get_module_source(resource.type, resource.provider)

        # Base variables shared across all primitives
        variables: Dict[str, Any] = {
            "provider": resource.provider.value,
            "metadata": resource.metadata.model_dump() if resource.metadata else {},
        }

        if isinstance(resource, ComputeInstanceResource):
            variables.update(
                {
                    "region": resource.region,
                    "size": resource.parameters.size,
                    "os": resource.parameters.os,
                    "disk_size_gb": resource.parameters.disk_size_gb,
                }
            )
        elif isinstance(resource, NetworkFirewallRuleResource):
            variables.update(
                {
                    "allow_ports": resource.parameters.allow_ports,
                    "source": resource.parameters.source,
                }
            )
            if resource.region:
                variables["region"] = resource.region
        elif isinstance(resource, SqlInstanceResource):
            variables.update(
                {
                    "region": resource.region,
                    "engine": resource.parameters.engine,
                    "engine_version": resource.parameters.engine_version,
                    "size": resource.parameters.size,
                    "storage_gb": resource.parameters.storage_gb,
                    "publicly_accessible": resource.parameters.publicly_accessible,
                    "username": resource.parameters.username,
                    "password": resource.parameters.password,
                }
            )

        modules.append(
            {
                "name": resource.id,
                "source": module_source,
                "type": resource.type.value,
                "provider": resource.provider.value,
                "variables": variables,
            }
        )

    return {
        "deployment_id": config.deployment_id,
        "modules": modules,
    }
