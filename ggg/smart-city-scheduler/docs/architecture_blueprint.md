# Part 2 — Secure Cloud-IoT Deployment Blueprint

## Scope

This blueprint deploys the **scheduler and Banker's-Algorithm engine from Part 1** as the fixed compute core. The same Part 1 engine includes FCFS, SJF, SRTF, Round Robin, priority scheduling, Peterson's Algorithm, Banker's Algorithm, and paging/segmentation translation. No replacement job list or replacement algorithm is introduced.

## 9. Distributed architecture and communication plan

### Chosen architecture: Client-Server

The architecture is **Client-Server**. Zone-A, Zone-B, and Zone-C controllers act as clients. A central Smart City Operations service acts as the server-side entry point and invokes the **scheduler and Banker's-Algorithm engine from Part 1** in the Cloud Platform Layer.

This choice is justified by three criteria:

1. **Transparency:** zone controllers do not need to know where the Part 1 engine is physically running. They submit jobs and receive results through a stable service endpoint.
2. **Scalability:** the central compute service can run multiple stateless instances of the Part 1 engine behind a load balancer as the number of sensor events increases.
3. **Fault tolerance:** redundant server instances can be deployed across availability zones. A failed application instance does not require every zone controller to be redesigned.

A client-server design does have a central service dependency, so high availability is required. The design therefore uses multiple application instances, health checks, replicated data, and an alternate controller retry path.

### Data flow A — real-time public-safety alert

**Choice: synchronous HTTPS.**

A zone controller sends a public-safety alert using HTTPS to the cloud API. The API validates the request and invokes the **scheduler and Banker's-Algorithm engine from Part 1** when compute/resource admission is required, then returns an acknowledgement to the controller.

HTTPS is selected because public-safety alerts are security-sensitive and the sender benefits from an immediate acknowledgement. TLS protects the alert during transport and HTTP gives the service a clear request/response model.

### Data flow B — full-day sensor log archival

**Choice: asynchronous MQTT.**

At the end of the day, the controller publishes its sensor log as an MQTT message to an ingestion topic. A cloud consumer receives the message and stores it asynchronously; the consumer can invoke the **scheduler and Banker's-Algorithm engine from Part 1** for any required batch processing without making the zone controller wait for the complete archival operation.

MQTT is appropriate because it is lightweight, supports intermittent IoT connectivity, and decouples the publisher from the archival worker.

## 10. VPC-based network boundary

I would use **one VPC containing three dedicated private subnet groups**, one for each zone:

- Zone-A private subnet group
- Zone-B private subnet group
- Zone-C private subnet group

The **Cloud Platform Layer containing the Part 1 engine** is placed in a separate private application subnet group within the same VPC. The public-facing API/load-balancer tier is isolated in public subnets.

A single VPC provides one logically isolated cloud network while custom subnets provide independent routing and security policies. This is preferable here to three unrelated VPCs because the three zones need controlled communication with the common Cloud Platform Layer while still requiring cross-zone isolation.

### Actual boundary-enforcement control

The cross-zone boundary is enforced by **security-group rules**:

- Zone-A security group allows outbound traffic only to the approved API/engine security group and required infrastructure services.
- Zone-B security group has the equivalent policy for Zone-B.
- Zone-C has the equivalent policy for Zone-C.
- No Zone-A security-group rule permits inbound traffic from the Zone-B security group.
- No Zone-B rule permits inbound traffic from Zone-A.

The dashboard is not the security boundary. It only consumes data after the VPC/network controls have permitted the request.

The **scheduler and Banker's-Algorithm engine from Part 1** therefore receives requests through the permitted application path rather than through direct cross-zone connections.

## 11. Six network-security objectives

| Objective | Specific control | How it protects this platform |
|---|---|---|
| Protect sensitive data | AES-256 encryption at rest with cloud KMS-managed keys | Sensor logs, job data, and Part 1 engine output stored in cloud storage/database are encrypted so a stolen storage medium or unauthorized raw storage access does not reveal the data. |
| Authentication | Mutual TLS certificates for zone controllers | Each controller proves its device identity before sending data to the API that invokes the **Part 1 engine**. A copied application credential alone is insufficient without the device certificate/private key. |
| Authorization | IAM least-privilege roles plus resource policies | Controllers can submit only their own zone's data and cannot administer the Part 1 engine or read another zone's private records. |
| Prevent cyber attacks | AWS WAF-style web application firewall rules plus rate limiting | Malicious HTTP requests, common injection patterns, and request floods are filtered before reaching the API that invokes the **Part 1 engine**. |
| Secure communication | TLS 1.3 for HTTPS and TLS-protected MQTT | Public-safety alerts and sensor data are encrypted and integrity-protected while travelling between controllers and cloud services. |
| Ensure availability | Multi-AZ redundant application instances and health-checked load balancing | If an application instance running the **Part 1 engine** fails, traffic can move to a healthy instance, reducing service interruption for all three zones. |

## 12. IAM roles and data protection

### IAM role table

| Role | Permission set |
|---|---|
| Zone Operator | Submit jobs for the assigned zone; read that zone's scheduler results; cannot modify IAM, network rules, or other zones. |
| City Dashboard Admin | Read aggregated results from all zones; manage dashboard configuration; cannot alter the Part 1 engine code or security policies. |
| Auditor | Read immutable audit logs and configuration history; no permission to submit jobs, change scheduling, or modify stored data. |

These roles are intentionally distinct. The **scheduler and Banker's-Algorithm engine from Part 1** is treated as a protected compute service rather than an object that ordinary operators can modify.

### Data protection map

| Data state | Technique | Concrete example |
|---|---|---|
| At rest | AES-256 encryption using KMS-managed keys | The fixed `JOBS` data and scheduler results stored in cloud storage/database are encrypted at rest. |
| In transit | TLS 1.3 | A Zone-B public-safety alert travelling to the dashboard/API is encrypted and integrity-protected. |
| In use | Memory isolation plus process/container isolation | The **Banker's-Algorithm safety check from Part 1** runs in protected application memory; other workloads cannot directly access its process memory. |

## 13. IoT connectivity and architecture layers

### Sensor/device types

| Device | Technology | Reason |
|---|---|---|
| Traffic-camera trigger | Wi-Fi | Cameras are relatively high-bandwidth devices and are commonly installed where local wireless infrastructure and continuous power are available. |
| Environmental sensor | LoRaWAN | Environmental sensors can transmit small readings over long distances while using very little battery power. |
| Public-safety wearable | NB-IoT | A wearable can use cellular IoT coverage without requiring a local Wi-Fi network, with low-power operation suitable for periodic alerts/telemetry. |

Each device sends authenticated data toward the zone controller/gateway. The resulting job is then sent to the cloud service containing the **scheduler and Banker's-Algorithm engine from Part 1**.

### Six IoT architecture layers

1. **Physical Environment:** roads, traffic conditions, air-quality conditions, public-safety personnel, and the physical areas of Zones A, B, and C.
2. **Perception/Device:** traffic-camera triggers, environmental sensors, and public-safety wearables.
3. **Gateway:** each zone controller collects/normalizes device messages and authenticates them before forwarding cloud requests.
4. **Network Communication:** Wi-Fi, LoRaWAN, NB-IoT, and secured IP transport carry data from the controllers toward the cloud service.
5. **Cloud Platform:** **the scheduler and Banker's-Algorithm engine from Part 1**, including the scheduling, Peterson synchronization, deadlock-safety, and memory-translation components, runs as the fixed compute core.
6. **Application:** Smart City Operations dashboard, alert management, reporting, and operator-facing monitoring consume processed results.

The Part 1 engine is therefore explicitly the Cloud Platform Layer rather than a separate application replacement.

## 14. Threats and mitigations

### Threat 1 — IoT device spoofing

An attacker could impersonate a traffic sensor or wearable and inject false jobs into the **Part 1 engine**.

**Mitigation:** use per-device certificates and mutual TLS, with certificate rotation and device revocation. The gateway accepts messages only from authenticated devices.

### Threat 2 — MQTT/message interception

An attacker could attempt to observe or modify sensor logs while they travel to the cloud.

**Mitigation:** use TLS-protected MQTT with device authentication and reject connections using invalid certificates. This protects data before it reaches the cloud service containing the **Part 1 engine**.

### Threat 3 — Cloud API denial of service

An attacker could flood the API endpoint that feeds jobs to the **scheduler and Banker's-Algorithm engine from Part 1**, consuming compute capacity.

**Mitigation:** place a web application firewall and rate limiter in front of the API, use autoscaling, and maintain multiple healthy application instances.

### Threat 4 — Cross-zone unauthorized access

A compromised Zone-A controller could attempt to connect directly to Zone-B resources.

**Mitigation:** separate private subnet groups and enforce security-group rules that permit only approved application paths. Zone-A and Zone-B have no direct inbound security-group permission from one another.

### Threat 5 — Excessive cloud privileges

A compromised operator account could attempt to modify the scheduling service or read all sensor data.

**Mitigation:** use the three least-privilege IAM roles defined above, require strong authentication for administrative accounts, and log privileged actions for audit review.

## End-to-end deployment flow

The final deployment path is:

1. IoT sensors generate events in Zone-A, Zone-B, or Zone-C.
2. The zone controller authenticates and normalizes the device data.
3. Real-time alerts use synchronous HTTPS; daily archival uses asynchronous MQTT.
4. VPC security groups and subnet boundaries enforce the network boundary.
5. The central API authenticates and authorizes the controller.
6. The request reaches the private Cloud Platform Layer.
7. **The scheduler and Banker's-Algorithm engine from Part 1** runs the exact fixed job/safety logic described in this repository.
8. Results are returned to the Smart City Operations application or stored for asynchronous processing.
9. Encryption, IAM, network controls, logging, rate limiting, and redundant instances protect the service.

No cloud resource is provisioned by this project. This document is the deployment design for the exact Part 1 engine.
