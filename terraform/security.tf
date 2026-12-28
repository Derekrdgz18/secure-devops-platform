resource "aws_security_group" "load_balancer" {
  name        = "${var.project_name}-lb-sg"
  description = "Security group for public load balancer"
  vpc_id      = aws_vpc.main.id

  tags = {
    Name = "${var.project_name}-lb-sg"
  }
}

resource "aws_security_group" "application" {
  name        = "${var.project_name}-app-sg"
  description = "Security group for private application"
  vpc_id      = aws_vpc.main.id

  tags = {
    Name = "${var.project_name}-app-sg"
  }
}

resource "aws_vpc_security_group_ingress_rule" "https" {
  security_group_id = aws_security_group.load_balancer.id
  cidr_ipv4         = "0.0.0.0/0"
  from_port         = 443
  to_port           = 443
  ip_protocol       = "tcp"
}

resource "aws_vpc_security_group_ingress_rule" "application" {
  security_group_id            = aws_security_group.application.id
  referenced_security_group_id = aws_security_group.load_balancer.id
  from_port                    = 8000
  to_port                      = 8000
  ip_protocol                  = "tcp"
}

resource "aws_vpc_security_group_egress_rule" "lb_to_app" {
  security_group_id            = aws_security_group.load_balancer.id
  referenced_security_group_id = aws_security_group.application.id
  from_port                    = 8000
  to_port                      = 8000
  ip_protocol                  = "tcp"
}
