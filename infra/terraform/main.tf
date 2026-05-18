data "alicloud_zones" "available" {
  count                       = var.enable_cloud_resources ? 1 : 0
  available_resource_creation = "VSwitch"
}

resource "alicloud_vpc" "main" {
  count      = var.enable_cloud_resources ? 1 : 0
  vpc_name   = "${local.name_prefix}-vpc"
  cidr_block = var.vpc_cidr
  tags       = local.tags
}

resource "alicloud_vswitch" "worker" {
  count        = var.enable_cloud_resources ? var.zone_count : 0
  vpc_id       = alicloud_vpc.main[0].id
  cidr_block   = cidrsubnet(var.vpc_cidr, 8, count.index + 1)
  zone_id      = local.selected_zones[count.index]
  vswitch_name = "${local.name_prefix}-worker-${count.index + 1}"
  tags         = local.tags
}

resource "alicloud_vswitch" "pod" {
  count        = var.enable_cloud_resources ? var.zone_count : 0
  vpc_id       = alicloud_vpc.main[0].id
  cidr_block   = cidrsubnet(var.vpc_cidr, 8, count.index + 101)
  zone_id      = local.selected_zones[count.index]
  vswitch_name = "${local.name_prefix}-pod-${count.index + 1}"
  tags         = local.tags
}

resource "alicloud_cs_managed_kubernetes" "ack" {
  count = var.enable_cloud_resources ? 1 : 0

  name                 = "${local.name_prefix}-ack"
  cluster_spec         = var.ack_cluster_spec
  profile              = "Default"
  vswitch_ids          = alicloud_vswitch.worker[*].id
  pod_vswitch_ids      = alicloud_vswitch.pod[*].id
  new_nat_gateway      = true
  service_cidr         = var.service_cidr
  slb_internet_enabled = false
  deletion_protection  = true
  timezone             = "Asia/Shanghai"

  addons {
    name = "terway-eniip"
  }

  addons {
    name = "coredns"
  }

  addons {
    name = "arms-prometheus"
  }

  tags = local.tags
}

resource "alicloud_cs_kubernetes_node_pool" "general" {
  count = var.enable_cloud_resources ? 1 : 0

  node_pool_name                = "${local.name_prefix}-general"
  cluster_id                    = alicloud_cs_managed_kubernetes.ack[0].id
  vswitch_ids                   = alicloud_vswitch.worker[*].id
  instance_types                = var.ack_node_instance_types
  instance_charge_type          = "PostPaid"
  system_disk_category          = var.worker_system_disk_category
  system_disk_size              = var.worker_system_disk_size
  system_disk_performance_level = var.worker_system_disk_performance_level
  key_name                      = var.worker_key_name
  desired_size                  = var.general_worker_desired_size
  install_cloud_monitor         = true

  labels {
    key   = "workload"
    value = "general"
  }

  labels {
    key   = "recruit-agent.io/node-pool"
    value = "general"
  }

  management {
    auto_repair     = true
    auto_upgrade    = true
    max_unavailable = 1
  }

  tags = local.tags
}

resource "alicloud_cs_kubernetes_node_pool" "temporal" {
  count = var.enable_cloud_resources ? 1 : 0

  node_pool_name                = "${local.name_prefix}-temporal"
  cluster_id                    = alicloud_cs_managed_kubernetes.ack[0].id
  vswitch_ids                   = alicloud_vswitch.worker[*].id
  instance_types                = var.ack_node_instance_types
  instance_charge_type          = "PostPaid"
  system_disk_category          = var.worker_system_disk_category
  system_disk_size              = var.worker_system_disk_size
  system_disk_performance_level = var.worker_system_disk_performance_level
  key_name                      = var.worker_key_name
  desired_size                  = var.temporal_worker_desired_size
  install_cloud_monitor         = true

  labels {
    key   = "workload"
    value = "temporal"
  }

  labels {
    key   = "recruit-agent.io/node-pool"
    value = "temporal"
  }

  taints {
    key    = "dedicated"
    value  = "temporal"
    effect = "NoSchedule"
  }

  management {
    auto_repair     = true
    auto_upgrade    = true
    max_unavailable = 1
  }

  tags = local.tags
}
