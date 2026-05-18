output "dry_run_message" {
  description = "Printed when cloud resources are disabled."
  value = var.enable_cloud_resources ? null : {
    status = "dry-run"
    next   = "Set enable_cloud_resources=true in a tfvars file and provide Alibaba Cloud credentials to plan real ACK resources."
  }
}

output "ack_cluster_id" {
  description = "ACK cluster ID."
  value       = try(alicloud_cs_managed_kubernetes.ack[0].id, null)
}

output "worker_vswitch_ids" {
  description = "Worker vSwitch IDs."
  value       = try(alicloud_vswitch.worker[*].id, [])
}

output "pod_vswitch_ids" {
  description = "Pod vSwitch IDs."
  value       = try(alicloud_vswitch.pod[*].id, [])
}

output "tair_connection_domain" {
  description = "Tair private connection domain."
  value       = try(alicloud_redis_tair_instance.cache[0].connection_domain, null)
}

output "oss_bucket_name" {
  description = "OSS bucket name for artifacts and encrypted evidence."
  value       = try(alicloud_oss_bucket.artifacts[0].bucket, null)
}

output "acr_instance_id" {
  description = "ACR Enterprise instance ID."
  value       = try(alicloud_cr_ee_instance.main[0].id, null)
}

output "mse_nacos_id" {
  description = "MSE Nacos cluster ID."
  value       = try(alicloud_mse_cluster.nacos[0].id, null)
}

output "mse_higress_id" {
  description = "MSE cloud-native gateway ID."
  value       = try(alicloud_mse_gateway.higress[0].id, null)
}

output "polardb_pg_cluster_id" {
  description = "PolarDB PostgreSQL cluster ID."
  value       = try(alicloud_polardb_cluster.pg[0].id, null)
}

output "polardb_pg_connection_string" {
  description = "PolarDB PostgreSQL private connection string."
  value       = try(alicloud_polardb_cluster.pg[0].connection_string, null)
}

output "polardb_pg_database_name" {
  description = "Initial application database name."
  value       = var.polardb_pg_database_name
}
