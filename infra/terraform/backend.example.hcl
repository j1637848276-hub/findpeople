# Terraform state backend. Pass this file with:
# terraform init -backend-config=backend.example.hcl
bucket              = "findpeople-terraform-state"
key                 = "ack/dev/terraform.tfstate"
region              = "cn-hangzhou"
tablestore_endpoint = ""
tablestore_table    = ""
encrypt             = true
