# ADR-0001: Containerized service foundation
Status: Accepted for demonstration
Decision: FastAPI microservices locally; AWS EKS managed node group for infrastructure foundation.
Rationale: clear separation of workloads and platform concerns, portability, standard Kubernetes operations.
Consequences: higher cost and complexity than Lambda/Fargate; workload deployment is deferred.
