locals {
  name_prefix     = "${var.project}-${var.environment}"
  selected_zones  = var.enable_cloud_resources ? (length(var.availability_zones) > 0 ? var.availability_zones : slice(data.alicloud_zones.available[0].zones[*].id, 0, var.zone_count)) : var.availability_zones
  oss_bucket_name = "${local.name_prefix}-${var.oss_bucket_suffix}"

  tags = {
    Project     = var.project
    Environment = var.environment
    Owner       = var.owner
    ManagedBy   = "terraform"
  }
}
