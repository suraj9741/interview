variable "name" {
  description = "Prefix for every resource name, e.g. sealing-prod-mumbai"
  type        = string
}

variable "region" {
  description = "AWS region of this VPC (used for the S3 endpoint service name)"
  type        = string
}

variable "cidr" {
  description = "VPC CIDR, must be a /16 and must not overlap other regions"
  type        = string
  validation {
    condition     = can(cidrnetmask(var.cidr)) && endswith(var.cidr, "/16")
    error_message = "cidr must be a valid /16, e.g. 10.20.0.0/16."
  }
}

variable "azs" {
  description = "Availability zones to use (at least 2: an ALB needs 2 AZs)"
  type        = list(string)
  validation {
    condition     = length(var.azs) >= 2
    error_message = "Give at least 2 AZs."
  }
}

variable "tags" {
  description = "Tags added to every resource"
  type        = map(string)
  default     = {}
}
