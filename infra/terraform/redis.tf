resource "alicloud_redis_tair_instance" "cache" {
  count = var.enable_cloud_resources ? 1 : 0

  payment_type       = "PayAsYouGo"
  instance_type      = "tair_rdb"
  engine_version     = "6.0"
  zone_id            = local.selected_zones[0]
  instance_class     = var.tair_instance_class
  shard_count        = var.tair_shard_count
  vswitch_id         = alicloud_vswitch.worker[0].id
  vpc_id             = alicloud_vpc.main[0].id
  tair_instance_name = "${local.name_prefix}-tair"
  vpc_auth_mode      = "Open"
  port               = 6379
  tags               = local.tags
}
