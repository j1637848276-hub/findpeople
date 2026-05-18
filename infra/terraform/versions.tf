terraform {
  required_version = ">= 1.6.0"

  required_providers {
    alicloud = {
      source  = "aliyun/alicloud"
      version = "~> 1.278.0"
    }
  }
}

provider "alicloud" {
  region                 = var.region
  access_key             = coalesce(var.alicloud_access_key, var.enable_cloud_resources ? "" : "dry-run-access-key")
  secret_key             = coalesce(var.alicloud_secret_key, var.enable_cloud_resources ? "" : "dry-run-secret-key")
  skip_region_validation = !var.enable_cloud_resources
}
