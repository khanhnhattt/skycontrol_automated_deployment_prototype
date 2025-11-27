from __future__ import annotations

import json

from helpers.terraform_helpers import orchestrate_deployment
from helpers.configuration_helpers import parse_deployment_config, build_terraform_spec


def main():
    print("Getting deployment configuration from deployment.json")
    with open("json/deployment.json", "r") as f:
        deployment = json.load(f)
    config = parse_deployment_config(deployment)
    terraform_spec = build_terraform_spec(config)

    print("Terraform specification generated successfully")

    # Save the Terraform specification to a file ready to be used by Terraform
    print("Saving Terraform specification to terraform_spec.json")
    with open("json/terraform_spec.json", "w") as f:
        json.dump(terraform_spec, f, indent=2)
    print("Terraform specification saved to terraform_spec.json")

    print("Orchestrating deployment")
    orchestrate_deployment(terraform_spec)
    print("Deployment orchestrated successfully")


if __name__ == "__main__":
    main()
