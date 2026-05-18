# Cluster setup runbook

This runbook bootstraps the FindPeople ACK platform foundation. It is scoped to
infrastructure and shared Kubernetes components only; business services are
deployed by later task cards.

## Scope

- ACK Pro cluster with 6 worker nodes: 4 general nodes and 2 Temporal-reserved nodes.
- VPC, worker vSwitches, pod vSwitches, OSS, ACR EE, Tair, MSE Nacos and MSE Higress.
- Helm base chart for namespaces, Higress ingress class and pinned component install plan.
- Reusable Helm service chart template with Deployment, Service, HPA, PDB, ConfigMap and ExternalSecret.

## Prerequisites

- Alibaba Cloud RAM user or role with least-privilege access for ACK, VPC, ECS, OSS, ACR, Tair and MSE.
- Terraform `>= 1.6`.
- Helm `>= 3.14`.
- `kubectl` configured after ACK is created.
- OSS bucket and TableStore lock table for remote Terraform state before production use.

Never commit AccessKey, kubeconfig, tfstate, HAR files or raw candidate data. The
default Terraform configuration sets `enable_cloud_resources = false`, so local
validation can run without cloud credentials or costs.

## Terraform dry run

```bash
cd infra/terraform
terraform init -backend=false
terraform fmt -check
terraform validate
terraform plan -input=false -refresh=false
```

The default plan is intentionally a no-credential dry run. It should show no
cloud resources created and a dry-run output message.

## Terraform real environment plan

Copy the example files outside source control or into a secure CI variable store.

```bash
cp backend.example.hcl backend.dev.hcl
cp terraform.tfvars.example dev.tfvars
```

Edit `dev.tfvars` and set:

- `enable_cloud_resources = true`
- `region`
- `availability_zones` if fixed zones are required
- `worker_key_name`
- `oss_bucket_suffix`
- environment-specific node counts and specs

Then run:

```bash
terraform init -backend-config=backend.dev.hcl
terraform plan -var-file=dev.tfvars -out=tfplan
```

Apply only after review:

```bash
terraform apply tfplan
```

## Kubeconfig

After ACK is created, download the cluster kubeconfig from the ACK console or
through the approved platform automation path. Store it in a local secret store;
do not commit it.

Verify access:

```bash
kubectl cluster-info
kubectl get nodes -o wide
```

## Helm base chart

The base chart vendors the pinned component charts for cert-manager,
metrics-server and external-secrets. It also creates the platform namespaces,
the Higress ingress class and a ConfigMap that records the component install
plan used by the cluster.

```bash
helm lint infra/helm/base
helm upgrade --install findpeople-base infra/helm/base \
  --namespace recruit-platform \
  --create-namespace \
  -f infra/helm/values/dev.yaml
```

If dependency versions change, rebuild the vendored chart archive files before
opening a PR:

```bash
helm repo add jetstack https://charts.jetstack.io
helm repo add metrics-server https://kubernetes-sigs.github.io/metrics-server/
helm repo add external-secrets https://charts.external-secrets.io
helm repo update
helm dependency build infra/helm/base
```

MSE Higress is provisioned by Terraform as the managed ingress gateway. Bind
application Ingress resources to `ingressClassName: higress`.

## Service chart template

Render the reusable service template before creating a concrete service chart:

```bash
helm template infra/helm/_template > /tmp/rendered.yaml
```

For a new service, copy `infra/helm/_template` into the service directory, set
`image.repository`, `externalSecret.dataFrom`, probes and resource requests, then
render with the environment overlay:

```bash
helm template candidate-api ./apps/candidate-api/chart \
  -f infra/helm/values/dev.yaml
```

## External secrets

The service template expects External Secrets Operator and a `ClusterSecretStore`
named `alicloud-kms`. The secret store itself requires a tenant-specific RAM
identity and is intentionally not hardcoded in this repo.

Expected service secret layout:

```text
findpeople/<env>/<service-name>
```

Do not put PII or LLM traces in Kubernetes Secret names, labels, annotations or
logs.

## Release pipeline linkage

The release workflow added in S0-T02 expects these CI secrets when publishing
images to ACR:

- `ACR_REGISTRY`
- `ACR_NAMESPACE`
- `ACR_USERNAME`
- `ACR_PASSWORD`

Concrete service chart deployments are added by later task cards.

## Rollback

For Helm components:

```bash
helm rollback <release> <revision> -n <namespace>
```

For development-only cloud resources, run `terraform destroy` only after human
approval and a reviewed plan:

```bash
terraform plan -destroy -var-file=dev.tfvars -out=destroy.tfplan
terraform apply destroy.tfplan
```

Production teardown must go through a separate change request.
