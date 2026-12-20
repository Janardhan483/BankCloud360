# Monitoring design
EKS control-plane logs are enabled in Terraform (30-day retention). Add CloudWatch Container Insights, RDS performance alarms, API error/latency SLOs, security findings, transfer reconciliation alerts and synthetic probes before any production release.
