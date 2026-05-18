# S0-T04 owns the full PolarDB-PG implementation.
# This placeholder keeps network naming and dependency boundaries explicit for S0-T03.
locals {
  polardb_pg_placeholder = {
    engine             = "PolarDB-PG"
    storage            = "PolarDB-PG + pgvector + RLS"
    planned_task       = "S0-T04"
    expected_vpc_id    = var.enable_cloud_resources ? try(alicloud_vpc.main[0].id, null) : null
    expected_vswitches = var.enable_cloud_resources ? try(alicloud_vswitch.worker[*].id, []) : []
  }
}
