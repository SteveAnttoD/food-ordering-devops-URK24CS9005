# Architecture Comparison – Monolithic vs Microservices

## 1. Monolithic Architecture
A monolithic architecture combines application features in one deployable application. In the proposed Food Ordering System, User Accounts, Restaurant Listing, Food Menu, Shopping Cart, Order Placement, Online Payment, Order Tracking and Delivery Management reside in a single Node.js and Express.js codebase with a shared PostgreSQL database.

![Monolithic Architecture](../Diagram/Monolithic%20Architecture.png)

Request flow: Client → REST API router and middleware → Controllers and business logic → Models → Shared database.

### Advantages
- Simple development, debugging and deployment.
- Local function calls avoid network communication overhead between modules.
- Shared database makes local transactions easier to manage.

### Disadvantages
- Changes generally require redeploying the entire application.
- Individual modules cannot be scaled independently as deployed units.
- A process-wide failure can affect all modules.

## 2. Microservices Architecture
A microservices architecture organizes business capabilities into independently deployable services. The proposed system separates the eight modules into services with independently owned data stores. An API Gateway routes client requests to the appropriate service. Services communicate through internal APIs or events as needed.

![Microservices Architecture](../Diagram/Micro%20service%20Architecture.png)

Request flow: Client → API Gateway → Target service → Service-owned database.

For example, the Order Service validates menu availability and pricing through the Menu Service. In the proposed extended design, order, payment and delivery status changes must be coordinated using reliable events or APIs with idempotency and recovery mechanisms.

### Advantages
- Independent deployment and scaling of services.
- Clear ownership of business capabilities and data.
- Better potential for failure isolation and parallel development.

### Disadvantages
- Increased networking, operational and testing complexity.
- Distributed transactions and eventual consistency require explicit design.
- Service failures can propagate without timeouts and appropriate isolation.

## 3. Comparison Table
| Parameter | Monolithic | Microservices |
|---|---|---|
| Code organization | Single deployable application | Separate deployable services |
| Database design | Shared database | Service-owned databases |
| Communication | Local function calls | REST APIs or events |
| Deployment | Deploy entire application | Deploy services independently |
| Scaling | Scale entire application | Scale selected services |
| Failure isolation | Limited at process level | Improved with appropriate isolation |
| Testing | Simpler integration testing | Contract and distributed testing required |
| Transactions | Local database transactions | Cross-service coordination required |
| Infrastructure | Relatively simple | More operational overhead |
| API Gateway | Optional | Central public entry point in this design |
| Suitable use | Small teams and early prototypes | Growing systems with independent scaling needs |

## 4. DevOps Workflow

![DevOps Workflow](../Diagram/Deveops%20workflow.png)

1. Analyze requirements and design architecture.
2. Develop application modules and track changes using Git.
3. Push code and documentation to GitHub.
4. Trigger GitHub Actions to install dependencies, check code and run automated tests.
5. Fix failures and repeat CI checks.
6. Build Docker images after successful checks.
7. Deploy to an Ubuntu server using Docker Compose (manual deployment in the current plan).
8. Perform health checks, inspect logs and gather feedback.
9. Use feedback to improve requirements and implementation.

## 5. Architecture Selection
A modular monolith is suitable for initial development and the laboratory prototype because it is easier to run and test. Microservices are appropriate when independent scaling, deployment or team ownership justifies the extra operational complexity. Both approaches should retain the same public API contract where possible.

## 6. Implementation Status
The supplied prototype demonstrates three modules (User, Menu and Order) in both architectures with in-memory storage. The eight-module PostgreSQL architecture shown in the diagrams is a proposed extension. Full end-to-end tests, automatic production deployment, centralized monitoring and the additional services are not established as completed.

## 7. Conclusion
Both architectures can support food ordering. Monolithic architecture prioritizes simplicity, while microservices prioritize independent deployment and scaling. DevOps practices improve repeatability, testing and operational visibility in either architecture.
