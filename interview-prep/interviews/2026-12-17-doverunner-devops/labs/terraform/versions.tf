terraform {
  required_version = ">= 1.10"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }

  # Remote state in S3 with S3-native locking (use_lockfile, Terraform >= 1.10).
  # The older DynamoDB table lock (dynamodb_table) is deprecated.
  backend "s3" {
    bucket       = "acme-terraform-state"
    key          = "network/prod/terraform.tfstate"
    region       = "ap-south-1"
    encrypt      = true
    use_lockfile = true
  }
}

provider "aws" {
  region = "ap-south-1"
  default_tags {
    tags = { project = "sealing", env = "prod", managed_by = "terraform" }
  }
}

# Second provider configuration for the other region, selected with provider = aws.seoul
provider "aws" {
  alias  = "seoul"
  region = "ap-northeast-2"
  default_tags {
    tags = { project = "sealing", env = "prod", managed_by = "terraform" }
  }
}
