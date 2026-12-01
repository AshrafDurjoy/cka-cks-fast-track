# AI guardrails as a Service Control Policy.
# The policy is built with jsonencode, so the tests can check it without AWS.
# Not applied anywhere yet. Condition keys are from memory: check each one against
# the "Actions, resources, and condition keys" page for the service before applying.

locals {
  statements = [
    {
      # Data residency: AI calls only in approved regions.
      Sid      = "DenyAIOutsideAllowedRegions"
      Effect   = "Deny"
      Action   = ["bedrock:*", "sagemaker:*"]
      Resource = "*"
      Condition = {
        StringNotEquals = { "aws:RequestedRegion" = var.allowed_regions }
      }
    },
    {
      # Approved models only. Anything else is denied.
      # Check: cross-region inference profiles use different ARNs and may need adding.
      Sid         = "DenyUnapprovedModels"
      Effect      = "Deny"
      Action      = ["bedrock:InvokeModel", "bedrock:InvokeModelWithResponseStream", "bedrock:Converse", "bedrock:ConverseStream"]
      NotResource = var.allowed_model_arns
    },
    {
      # Keep the audit trail: nobody turns off model invocation logging.
      Sid      = "DenyDisableInvocationLogging"
      Effect   = "Deny"
      Action   = ["bedrock:DeleteModelInvocationLoggingConfiguration"]
      Resource = "*"
    },
    {
      # GPU cost control: accelerator instances need a cost tag at launch.
      # Check: RunInstances request tags apply to the instance resource only.
      Sid      = "DenyUntaggedAcceleratorInstances"
      Effect   = "Deny"
      Action   = ["ec2:RunInstances"]
      Resource = "arn:aws:ec2:*:*:instance/*"
      Condition = {
        StringLike = { "ec2:InstanceType" = var.gpu_instance_patterns }
        Null       = { "aws:RequestTag/${var.cost_tag_key}" = "true" }
      }
    },
    {
      # Network boundary: SageMaker jobs and notebooks must run inside a VPC.
      Sid      = "DenySageMakerWithoutVpc"
      Effect   = "Deny"
      Action   = ["sagemaker:CreateNotebookInstance", "sagemaker:CreateTrainingJob", "sagemaker:CreateModel", "sagemaker:CreateProcessingJob"]
      Resource = "*"
      Condition = {
        Null = { "sagemaker:VpcSubnets" = "true" }
      }
    },
  ]

  policy_json = jsonencode({
    Version   = "2012-10-17"
    Statement = local.statements
  })
}

resource "aws_organizations_policy" "this" {
  count       = var.create_policy ? 1 : 0
  name        = var.name
  description = "Guardrails for AI workloads: regions, models, logging, GPU cost tags, VPC."
  type        = "SERVICE_CONTROL_POLICY"
  content     = local.policy_json
}

resource "aws_organizations_policy_attachment" "this" {
  for_each  = var.create_policy ? var.target_ids : toset([])
  policy_id = aws_organizations_policy.this[0].id
  target_id = each.value
}
