
# Secure DevOps Platform

A hands-on DevOps and cloud security portfolio project.

## Current Features
- Python Flask REST API
- Application health monitoring endpoint
- Simulated cloud asset inventory
- Automated testing with pytest

## Planned Integrations
- Docker
- Kubernetes
- GitHub Actions
- Trivy
- Terraform
- Ansible
- Helm and Argo CD
- Prometheus and Grafana

## API Endpoints
- `/` - Application information
- `/health` - Application health
- `/assets` - Simulated cloud asset inventory

## Kubernetes Validation

- Successfully deployed two application replicas.
- Configured ClusterIP networking.
- Implemented readiness and liveness probes.
- Implemented CPU and memory resource limits.
- Configured non-root execution and restricted privileges.
- Verified automatic Pod replacement.
- Verified manual horizontal scaling.

### Network Security Testing

Implemented an ingress NetworkPolicy intended to restrict
application traffic to Pods within the same namespace.

Testing identified a limitation in the local Kubernetes
environment: cross-namespace traffic remained accessible.

NetworkPolicy enforcement requires a compatible CNI.
Further validation using Calico or Cilium is planned## Container Vulnerability Triage

The initial Trivy scan identified 49 HIGH and 0 CRITICAL
vulnerability findings.

- 48 findings involved Debian operating system packages
  with no fixed versions reported.
- One finding involved setuptools (CVE-2025-47273).

### Setuptools False Positive Investigation

Local container inspection confirmed that pip 26.3 contains
SBOM metadata referencing setuptools 70.3.0.

However, the full setuptools package and the affected
package_index.py file were not found in the inspected image.

The finding is assessed as not affected for this image
based on the available evidence.

This assessment must be revalidated when the image changes.
Remaining vulnerabilities require continued monitoring.