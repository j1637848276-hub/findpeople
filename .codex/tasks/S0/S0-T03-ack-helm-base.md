# [S0-T03] ACK 集群 + Helm 基座

## Context
搭好 K8s 基座,后续所有服务通过 Helm 部署。

## Inputs
- 阿里云账号(可用 dev sub-account)
- ADR-0001 / 0006

## Deliverables
- `infra/terraform/`:
  - `main.tf`:VPC + ACK Pro 集群(3 master + 6 worker, 8C16G)
  - `polardb.tf`:PolarDB-PG 集群占位(实际由 S0-T04)
  - `redis.tf`:Tair 实例
  - `oss.tf`:bucket
  - `acr.tf`:ACR 镜像仓库
  - `mse.tf`:MSE Higress + Nacos
- `infra/helm/base/`:基础组件 chart(cert-manager、ingress、metrics-server、external-secrets)
- `infra/helm/_template/`:服务 chart 模板(Deployment、Service、HPA、PDB、ConfigMap、Secret 引用 external-secrets)
- `infra/helm/values/{dev,staging,prod}.yaml`
- `docs/runbook/cluster-setup.md`:集群初始化步骤

## Acceptance Criteria
```bash
terraform plan    # 无报错(可不实际 apply,凭据空时打印 plan)
helm lint infra/helm/base
helm template infra/helm/_template > /tmp/rendered.yaml  # 渲染成功
```

## Non-Goals
- 不实际拉起生产集群(本任务交付 IaC)
- 不部署业务服务(后续 task)

## References
- ADR-0001
- 阿里云 ACK 文档

## Risks / Notes
- Terraform 状态后端用 OSS,锁用 RAM 角色
- 节点池预留 2 个用于 Temporal worker(下游 S0-T07)
