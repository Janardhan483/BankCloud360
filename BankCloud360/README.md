# BankCloud360

**Reference implementation, not a production banking platform.** A GitHub-ready AWS banking architecture portfolio project featuring Terraform, FastAPI microservices, Jenkins CI, tests, and architecture decisions. All sample data is synthetic.

## Architecture

```mermaid
flowchart TB
  U[Client] --> ALB[Ingress / API endpoint]
  ALB --> EKS[EKS private worker nodes]
  EKS --> C[Customer API]
  EKS --> A[Account API]
  EKS --> T[Transaction API]
  EKS --> N[Notification API]
  C --> DB[(PostgreSQL RDS)]
  A --> DB
  T --> DB
  T --> N
  EKS --> CW[CloudWatch]
  subgraph VPC[Single-region VPC / 2 AZs]
    EKS
    DB
  end
```

The diagram is a **target architecture**. Terraform provisions networking, EKS and RDS; it does not install an ingress controller, deploy workloads, configure DNS, or provision a public ALB. Docker Compose is the local application demonstration. See [HLD](architecture/HLD.md) and [limitations](architecture/limitations.md).

## Repository
- `terraform/environments/dev`: AWS development foundation (VPC, private EKS nodes, RDS)
- `microservices`: four independently containerized FastAPI demos
- `cicd/Jenkinsfile`: test, build and optional push pipeline
- `architecture`: design, decisions and DR plan
- `security`: security checklist and IAM guidance
- `tests`: local integration tests

## Quick start (local, no AWS charges)
Prerequisites: Docker Engine + Compose plugin.

```bash
cp .env.example .env
docker compose up --build -d
docker compose ps
curl -fsS http://localhost:8001/health
curl -fsS http://localhost:8002/health
curl -fsS http://localhost:8003/health
curl -fsS http://localhost:8004/health
```

Sample API usage:
```bash
curl -X POST http://localhost:8001/customers -H 'Content-Type: application/json' -d '{"name":"Demo User"}'
curl -X POST http://localhost:8002/accounts -H 'Content-Type: application/json' -d '{"customer_id":1,"opening_balance":"100.00"}'
curl -X POST http://localhost:8002/accounts -H 'Content-Type: application/json' -d '{"customer_id":1,"opening_balance":"50.00"}'
curl -X POST http://localhost:8003/transfers -H 'Content-Type: application/json' -H 'Idempotency-Key: demo-transfer-001' -d '{"from_account":1,"to_account":2,"amount":"10.00"}'
```

All services share a single demo PostgreSQL database, but use separate schemas/tables. This is a teaching shortcut, **not** recommended service data ownership. Do not expose these unauthenticated endpoints to the Internet.

## Run tests
```bash
python -m pip install -r requirements-dev.txt
pytest -q
```
The unit tests use a temporary SQLite database. PostgreSQL behavior must also be tested before deployment.

## AWS foundation (billable)
Prerequisites: AWS CLI with authorized credentials, Terraform >= 1.6, permissions to create VPC/EKS/RDS/IAM resources, sufficient EKS and EC2 quotas. Review the plan, cost and organizational guardrails first.
```bash
cd terraform/environments/dev
cp terraform.tfvars.example terraform.tfvars
terraform init
terraform fmt -check
terraform validate
terraform plan -out=tfplan
# ONLY after reviewing plan and approving costs:
terraform apply tfplan
```
Use an encrypted remote state backend and state locking for team usage. Never commit `.tfstate`, secrets, `.env`, or `terraform.tfvars`. Destroy resources when done to avoid ongoing charges: `terraform destroy`.

**Not included:** Kubernetes workload deployment, image registry, ALB controller, TLS, production-grade authentication, dedicated per-service databases, multi-account governance, hybrid connectivity, cross-region DR, RBI certification or formal audit evidence. See the [roadmap](architecture/roadmap.md).

## CI
`cicd/Jenkinsfile` runs Python tests and builds four Docker images. Pushing images is optional and requires an explicitly configured Jenkins registry credential and repository prefix. No automatic AWS deployment is performed.

## License
MIT. See [LICENSE](LICENSE).
