resource "alicloud_cr_ee_instance" "main" {
  count = var.enable_cloud_resources && var.enable_acr_ee ? 1 : 0

  payment_type   = var.acr_payment_type
  period         = 1
  renew_period   = 0
  renewal_status = "ManualRenewal"
  instance_type  = var.acr_instance_type
  instance_name  = "${local.name_prefix}-acr"
}

resource "alicloud_cr_ee_namespace" "main" {
  count = var.enable_cloud_resources && var.enable_acr_ee ? 1 : 0

  instance_id        = alicloud_cr_ee_instance.main[0].id
  name               = var.project
  auto_create        = false
  default_visibility = "PRIVATE"
}

resource "alicloud_cr_ee_repo" "service_template" {
  count = var.enable_cloud_resources && var.enable_acr_ee ? 1 : 0

  instance_id = alicloud_cr_ee_instance.main[0].id
  namespace   = alicloud_cr_ee_namespace.main[0].name
  name        = "service-template"
  repo_type   = "PRIVATE"
  summary     = "Template repository for recruit-agent service images."
  detail      = "Concrete service repositories are added by later service tasks."
}
