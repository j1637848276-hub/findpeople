resource "alicloud_polardb_cluster" "pg" {
  count = var.enable_cloud_resources ? 1 : 0

  db_type          = "PostgreSQL"
  db_version       = var.polardb_pg_version
  db_node_class    = var.polardb_pg_node_class
  db_node_count    = var.polardb_pg_node_count
  pay_type         = "PostPaid"
  storage_pay_type = "PostPaid"
  storage_space    = var.polardb_pg_storage_space
  storage_type     = var.polardb_pg_storage_type
  tde_status       = "Enabled"
  deletion_lock    = 1
  zone_id          = local.selected_zones[0]
  vpc_id           = alicloud_vpc.main[0].id
  vswitch_id       = alicloud_vswitch.worker[0].id
  description      = "${local.name_prefix}-polardb-pg"

  db_cluster_ip_array {
    db_cluster_ip_array_name = "vpc"
    security_ips             = [var.vpc_cidr]
  }

  tags = merge(local.tags, {
    DataClass = "pii"
    Engine    = "postgresql"
  })
}

resource "alicloud_polardb_database" "recruit" {
  count = var.enable_cloud_resources ? 1 : 0

  db_cluster_id      = alicloud_polardb_cluster.pg[0].id
  db_name            = var.polardb_pg_database_name
  character_set_name = "UTF8"
  db_description     = "FindPeople application database."
}
