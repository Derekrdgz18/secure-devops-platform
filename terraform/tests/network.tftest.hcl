mock_provider "aws" {
  override_during = plan

  mock_data "aws_availability_zones" {
    defaults = {
      names = ["us-east-1a", "us-east-1b"]
    }
  }
}

run "validate_network_security" {
  command = plan

  assert {
    condition     = aws_vpc.main.cidr_block == "10.0.0.0/16"
    error_message = "Incorrect VPC CIDR."
  }

  assert {
    condition     = length(aws_subnet.main) == 4
    error_message = "Exactly four subnets are required."
  }

  assert {
    condition = alltrue([
      for subnet in aws_subnet.main :
      subnet.map_public_ip_on_launch == false
    ])
    error_message = "Automatic public IP assignment must be disabled."
  }

  assert {
    condition     = length(aws_route_table.main) == 2
    error_message = "Public and private route tables are required."
  }

  assert {
    condition     = aws_vpc_security_group_ingress_rule.https.from_port == 443
    error_message = "Public HTTPS ingress must use port 443."
  }

  assert {
    condition     = aws_vpc_security_group_ingress_rule.application.from_port == 8000
    error_message = "Application ingress must use port 8000."
  }
}

run "validate_iam_security" {
  command = plan

  assert {
    condition = (
      jsondecode(aws_iam_role.application.assume_role_policy).Statement[0].Principal.Service
      == "ec2.amazonaws.com"
    )
    error_message = "The application role must trust EC2."
  }

  assert {
    condition     = aws_iam_role_policy_attachment.ssm.policy_arn == "arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore"
    error_message = "The application role must use the approved SSM policy."
  }

  assert {
    condition     = aws_iam_instance_profile.application.role == aws_iam_role.application.name
    error_message = "The instance profile must reference the application role."
  }
}
