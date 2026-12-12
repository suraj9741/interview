# Same module, two regions, non-overlapping CIDRs (so the VPCs can be peered or joined by Transit Gateway later).

module "vpc_mumbai" {
  source = "./modules/vpc"
  name   = "sealing-prod-mumbai"
  region = "ap-south-1"
  cidr   = "10.20.0.0/16"
  azs    = ["ap-south-1a", "ap-south-1b", "ap-south-1c"]
}

module "vpc_seoul" {
  source    = "./modules/vpc"
  providers = { aws = aws.seoul }
  name      = "sealing-prod-seoul"
  region    = "ap-northeast-2"
  cidr      = "10.10.0.0/16"
  azs       = ["ap-northeast-2a", "ap-northeast-2b", "ap-northeast-2c"]
}

output "mumbai_private_subnets" {
  value = module.vpc_mumbai.private_subnet_ids
}

output "seoul_private_subnets" {
  value = module.vpc_seoul.private_subnet_ids
}
