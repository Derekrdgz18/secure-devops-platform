# Observability and Monitoring

## Overview

The Secure DevOps Platform uses Prometheus, Grafana,
Prometheus Operator, and Alertmanager to monitor Kubernetes
infrastructure and application performance.

## Environment

- Windows with WSL
- Docker Desktop Kubernetes
- Helm chart: kube-prometheus-stack
- Chart version: 96.11.0
- Monitoring namespace: monitoring
- Application namespace: secure-devops-gitops

## Installation

Ensure Kubernetes is running and the current context is
docker-desktop.

```bash
kubectl config current-context

helm repo add prometheus-community \
  https://prometheus-community.github.io/helm-charts

helm repo update

kubectl create namespace monitoring
```

Create the Grafana administrator Secret if it does not
already exist.

```bash
kubectl create secret generic grafana-admin \
  --namespace monitoring \
  --from-literal=admin-user=admin \
  --from-literal=admin-password="$(python -c 'import secrets; print(secrets.token_urlsafe(24))')"
```

Never commit the generated password or Kubernetes Secret
contents to Git.

Install the pinned monitoring stack:

```bash
helm upgrade --install monitoring \
  prometheus-community/kube-prometheus-stack \
  --namespace monitoring \
  --version 96.11.0 \
  --values monitoring/values.yaml \
  --wait \
  --timeout 10m
```

The Helm command assumes execution from the repository root.

## Application Integration

The Flask API exposes Prometheus metrics at /metrics.

The application records:

- HTTP request counts
- HTTP status codes
- Request processing duration

Health probes and metrics scrapes are excluded from
application request statistics.

The application Helm chart includes an optional ServiceMonitor.
Monitoring is enabled for the Argo CD GitOps deployment.

The restricted Argo CD AppProject permits ServiceMonitor
resources. Apply the updated bootstrap project configuration
before synchronizing the monitoring-enabled application:

```bash
kubectl apply -f gitops/project.yaml
```

## Alerting

Install the custom Prometheus alert rules after the monitoring
stack is available:

```bash
kubectl apply -f monitoring/alerts.yaml
```

Custom alerts monitor:

- Deployment replica mismatches
- Unavailable application metrics targets
- Elevated HTTP 5xx error rates

A temporary synthetic alert was used to validate delivery
from Prometheus to Alertmanager without disrupting the API.

External notification destinations are not configured.

## Grafana Dashboard

Access Grafana locally:

```bash
kubectl port-forward -n monitoring \
  svc/monitoring-grafana 3000:80 \
  --address 127.0.0.1
```

Open http://localhost:3000 in a browser.

The exported dashboard is stored in:

monitoring/dashboards/secure-devops-platform.json

Import this JSON through Grafana to restore the dashboard.

Grafana persistence is disabled in this local lab, so the
version-controlled dashboard provides a recovery mechanism.

## Troubleshooting

### Node-exporter startup failure

Docker Desktop produced a container startup failure because
the host root filesystem did not support the requested mount
propagation mode.

Resolved using:

```yaml
prometheus-node-exporter:
  hostRootFsMount:
    mountPropagation: None
```

### Argo CD synchronization failure

The restricted AppProject initially blocked ServiceMonitor
resources.

Resolved by explicitly permitting the monitoring.coreos.com
ServiceMonitor resource kind, without enabling wildcard
permissions.

### Container resource metrics

Docker Desktop exposes pod-level cgroup metrics. CPU and
memory queries were adjusted to use the available pod-level
series instead of excluding them.

### Local Kubernetes monitoring limitations

The controller-manager, scheduler, etcd, and kube-proxy
metrics endpoints returned connection-refused errors when
scraped through the node address.

The Kubernetes node remained Ready and the system pods
remained Running and Ready.

Control-plane networking was left unchanged to preserve
the existing security configuration. These scrape targets
remain documented monitoring coverage limitations.

## Validation

- 10 automated Python tests passed.
- Helm lint and Kubernetes server dry-run passed.
- GitHub Actions image build, publication and promotion passed.
- Argo CD synchronization completed successfully after the
  project permission correction.
- Three application replicas were available.
- All three application Prometheus scrape targets returned up=1.
- Custom request and latency metrics were verified.
- Custom alert rules loaded successfully.
- Synthetic alert delivery to Alertmanager was verified.