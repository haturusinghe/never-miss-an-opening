#!/usr/bin/env bash

# shebang : Use the Bash interpreter found in the environment to execute this script.

set -euo pipefail

ACTION="${1:-plan}"

RESOURCE_GROUP="labwatch-rg"
LOCATION="swedencentral"
SSH_PUBLIC_KEY=$(cat ~/.ssh/labwatch.pub)

VM_ROLE_ID=$(az role definition list \
  --name "Virtual Machine Contributor" \
  --query "[0].name" \
  --output tsv)

case "$ACTION" in
    plan)
        echo "Previwing infrastrcture changes"
        az deployment group what-if \
        --resource-group "$RESOURCE_GROUP" \
        --template-file infra/main.bicep \
        --parameters location="$LOCATION" projectName="labwatch" sshPublicKey="$SSH_PUBLIC_KEY" vmRoleId="$VM_ROLE_ID"
    ;;
    apply)
        echo "Deploying infrastrcture changes"
        az group create \
        --name "$RESOURCE_GROUP" \
        --location "$LOCATION"
        az deployment group create \
        --resource-group "$RESOURCE_GROUP" \
        --template-file infra/main.bicep \
        --parameters location="$LOCATION" projectName="labwatch" sshPublicKey="$SSH_PUBLIC_KEY" vmRoleId="$VM_ROLE_ID"
    ;;
    *)
        echo "Usage: plan|apply"
        exit 1
    ;;
esac

