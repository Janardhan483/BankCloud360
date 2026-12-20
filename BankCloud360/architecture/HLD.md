# High-Level Design

## Scope
- Dev reference: one AWS account, one region (`ap-south-1` default), two AZs.
- VPC `/16`, two public and two private `/24` subnets; NAT gateway in one public subnet.
- EKS managed node group in private subnets; restricted public API endpoint plus private endpoint.
- Private encrypted PostgreSQL RDS; backup retention 7 days.
- Four independently packaged FastAPI services for local Docker Compose.

## Intended production target (NOT provisioned)
Organizations and SCP guardrails, dedicated workload/security/logging accounts, TGW hub/spoke, Direct Connect with VPN failover, WAF + API Gateway/ALB, private EKS API, workload identity, KMS customer-managed keys, secrets rotation, audit retention, Multi-AZ database, and cross-region DR. All need threat modeling, budget approval and implementation.

## Data flows
Client -> authenticated API edge -> application -> PostgreSQL; transfer uses single SQL transaction, sorted row locking, unique idempotency key and paired ledger entries. Notifications are stubbed, not delivered.

## Architecture acceptance checks
1. No public RDS endpoint; encryption enabled.
2. EKS workers in private subnets; API CIDRs limited to trusted locations.
3. No secrets in Git; use secure CI secrets and encrypted state.
4. Test insufficient funds, replay and ledger balance.
5. Verify AZ failures, RPO/RTO, restore tests before claiming resilience.
