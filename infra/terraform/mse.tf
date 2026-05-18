resource "alicloud_mse_cluster" "nacos" {
  count = var.enable_cloud_resources ? 1 : 0

  cluster_specification = var.mse_nacos_specification
  cluster_type          = "Nacos-Ans"
  cluster_version       = "NACOS_2_0_0"
  version_code          = "LATEST"
  instance_count        = 3
  net_type              = "privatenet"
  pub_network_flow      = "0"
  connection_type       = "slb"
  cluster_alias_name    = "${local.name_prefix}-nacos"
  mse_version           = "mse_pro"
  vswitch_id            = alicloud_vswitch.worker[0].id
  vpc_id                = alicloud_vpc.main[0].id
  tags                  = local.tags
}

resource "alicloud_mse_gateway" "higress" {
  count = var.enable_cloud_resources ? 1 : 0

  gateway_name              = "${local.name_prefix}-higress"
  replica                   = 2
  spec                      = var.mse_gateway_spec
  vswitch_id                = alicloud_vswitch.worker[0].id
  backup_vswitch_id         = alicloud_vswitch.worker[1].id
  vpc_id                    = alicloud_vpc.main[0].id
  enterprise_security_group = true
  delete_slb                = true
}
