# EKS lab. Not validated. Run terraform init and terraform validate on your Mac first.
# Module versions are from memory. Check the registry pages before applying.
data "aws_availability_zones" "available" {
  state = "available"
}

module "vpc" {
  source  = "terraform-aws-modules/vpc/aws"
  version = "~> 5.0"

  name = var.name
  cidr = "10.20.0.0/16"
  azs  = slice(data.aws_availability_zones.available.names, 0, 2)

  private_subnets = ["10.20.1.0/24", "10.20.2.0/24"]
  public_subnets  = ["10.20.101.0/24", "10.20.102.0/24"]

  enable_nat_gateway = true
  single_nat_gateway = true # cheaper for a lab
}

module "eks" {
  source  = "terraform-aws-modules/eks/aws"
  version = "~> 20.0"

  cluster_name    = var.name
  cluster_version = "1.31" # check the version EKS supports today
  vpc_id          = module.vpc.vpc_id
  subnet_ids      = module.vpc.private_subnets

  cluster_endpoint_public_access           = true
  enable_cluster_creator_admin_permissions = true

  eks_managed_node_groups = {
    general = {
      instance_types = ["t3.medium"]
      min_size       = 1
      max_size       = 2
      desired_size   = 1
    }
    # Stage 9 only. Costs real money. Uncomment, apply, measure, destroy.
    # gpu = {
    #   instance_types = ["g5.xlarge"]
    #   ami_type       = "AL2023_x86_64_NVIDIA"
    #   min_size       = 0
    #   max_size       = 1
    #   desired_size   = 1
    #   taints = { gpu = { key = "nvidia.com/gpu", value = "true", effect = "NO_SCHEDULE" } }
    #   labels = { accelerator = "gpu" }
    #   tags   = { CostCentre = "lab-gpu" }   # required by the GPU cost-tag guardrail
    # }
  }
}

output "cluster_name" {
  value = module.eks.cluster_name
}
