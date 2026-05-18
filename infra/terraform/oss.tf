resource "alicloud_oss_bucket" "artifacts" {
  count         = var.enable_cloud_resources ? 1 : 0
  bucket        = local.oss_bucket_name
  storage_class = "Standard"

  server_side_encryption_rule {
    sse_algorithm = "AES256"
  }

  versioning {
    status = "Enabled"
  }

  tags = local.tags
}

resource "alicloud_oss_bucket_acl" "artifacts" {
  count  = var.enable_cloud_resources ? 1 : 0
  bucket = alicloud_oss_bucket.artifacts[0].bucket
  acl    = "private"
}
