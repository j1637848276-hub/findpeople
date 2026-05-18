variable "enable_cloud_resources" {
  description = "When false, terraform plan is a no-credential dry run and creates no cloud resources."
  type        = bool
  default     = false
}

variable "region" {
  description = "Alibaba Cloud region for the recruiting platform."
  type        = string
  default     = "cn-hangzhou"
}

variable "alicloud_access_key" {
  description = "Alibaba Cloud AccessKey ID. Leave null for local dry-run plans."
  type        = string
  default     = null
  sensitive   = true
}

variable "alicloud_secret_key" {
  description = "Alibaba Cloud AccessKey secret. Leave null for local dry-run plans."
  type        = string
  default     = null
  sensitive   = true
}

variable "project" {
  description = "Project slug used in resource names and tags."
  type        = string
  default     = "findpeople"
}

variable "environment" {
  description = "Deployment environment."
  type        = string
  default     = "dev"

  validation {
    condition     = contains(["dev", "staging", "prod"], var.environment)
    error_message = "environment must be one of dev, staging, prod."
  }
}

variable "owner" {
  description = "Owner tag for cost allocation."
  type        = string
  default     = "platform"
}

variable "availability_zones" {
  description = "Optional fixed zones. Leave empty to let Terraform query VSwitch-capable zones."
  type        = list(string)
  default     = []
}

variable "zone_count" {
  description = "Number of zones used by the ACK control plane and worker/pod vSwitches."
  type        = number
  default     = 3
}

variable "vpc_cidr" {
  description = "VPC CIDR block."
  type        = string
  default     = "10.60.0.0/16"
}

variable "service_cidr" {
  description = "ACK Kubernetes service CIDR."
  type        = string
  default     = "10.61.0.0/16"
}

variable "ack_cluster_spec" {
  description = "ACK managed cluster specification. ack.pro.small creates a Professional managed cluster."
  type        = string
  default     = "ack.pro.small"
}

variable "ack_node_instance_types" {
  description = "ACK worker node ECS types. ecs.c7.2xlarge is 8 vCPU / 16 GiB."
  type        = list(string)
  default     = ["ecs.c7.2xlarge"]
}

variable "worker_key_name" {
  description = "Existing Alibaba Cloud ECS key pair name for ACK worker SSH access."
  type        = string
  default     = "findpeople-dev-worker-key"
}

variable "general_worker_desired_size" {
  description = "General-purpose worker node count."
  type        = number
  default     = 4
}

variable "temporal_worker_desired_size" {
  description = "Worker nodes reserved for Temporal workloads."
  type        = number
  default     = 2
}

variable "worker_system_disk_category" {
  description = "ACK worker system disk category."
  type        = string
  default     = "cloud_essd"
}

variable "worker_system_disk_size" {
  description = "ACK worker system disk size in GiB."
  type        = number
  default     = 120
}

variable "worker_system_disk_performance_level" {
  description = "ESSD performance level for worker system disks."
  type        = string
  default     = "PL1"
}

variable "tair_instance_class" {
  description = "Tair instance class for Redis-compatible cache."
  type        = string
  default     = "tair.rdb.2g"
}

variable "tair_shard_count" {
  description = "Tair shard count."
  type        = number
  default     = 2
}

variable "oss_bucket_suffix" {
  description = "Globally unique suffix for OSS bucket names."
  type        = string
  default     = "replace-me"
}

variable "enable_acr_ee" {
  description = "Create ACR Enterprise Edition resources when cloud resources are enabled."
  type        = bool
  default     = true
}

variable "acr_instance_type" {
  description = "ACR Enterprise Edition instance type."
  type        = string
  default     = "Advanced"
}

variable "acr_payment_type" {
  description = "ACR payment type."
  type        = string
  default     = "Subscription"
}

variable "mse_nacos_specification" {
  description = "MSE Nacos engine specification."
  type        = string
  default     = "MSE_SC_1_2_60_c"
}

variable "mse_gateway_spec" {
  description = "MSE cloud-native gateway specification."
  type        = string
  default     = "MSE_GTW_2_4_200_c"
}

variable "polardb_pg_version" {
  description = "PolarDB for PostgreSQL major version."
  type        = string
  default     = "14"
}

variable "polardb_pg_node_class" {
  description = "PolarDB PostgreSQL node class. polar.pg.x4.large is 4 vCPU / 16 GiB."
  type        = string
  default     = "polar.pg.x4.large"
}

variable "polardb_pg_node_count" {
  description = "PolarDB PostgreSQL node count. 2 means one primary plus one read-only standby node."
  type        = number
  default     = 2
}

variable "polardb_pg_storage_space" {
  description = "PolarDB PostgreSQL reserved storage in GiB."
  type        = number
  default     = 200
}

variable "polardb_pg_storage_type" {
  description = "PolarDB PostgreSQL Enterprise Edition storage type."
  type        = string
  default     = "PSL4"
}

variable "polardb_pg_database_name" {
  description = "Initial application database name in the PolarDB PostgreSQL cluster."
  type        = string
  default     = "recruit"
}
