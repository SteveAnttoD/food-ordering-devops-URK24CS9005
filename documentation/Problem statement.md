# Food Ordering System – Problem Statement

## 1. Introduction
A Food Ordering System is a digital platform that allows customers to discover restaurants, browse menus, add food items to a cart, place orders, make payments and track deliveries. Restaurant administrators manage menus and orders, while delivery personnel update delivery progress.

## 2. Problem Statement
Traditional food ordering through telephone calls and manual records can lead to incorrect orders, delayed communication, inconsistent pricing and difficulties tracking delivery. A centralized digital platform is required to automate ordering and provide reliable information to customers, restaurants and delivery personnel. The project also demonstrates how monolithic and microservices architectures can address these requirements using DevOps practices.

## 3. Objectives
- Provide a simple and secure food ordering experience.
- Automate menu management, order placement and status updates.
- Design versioned REST APIs for customer and administrative applications.
- Compare a single deployable monolith with independently deployable microservices.
- Use Git, GitHub Actions and Docker to support repeatable testing and deployment.

## 4. Functional Requirements

| Module | Requirement |
|---|---|
| User Accounts | Register, log in, manage identity and enforce role-based access. |
| Restaurant Listing | Browse restaurants and their details. |
| Food Menu | Browse available food items; administrators manage prices and availability. |
| Shopping Cart | Add, update and remove food items before checkout. |
| Order Placement | Validate items, calculate totals and create orders. |
| Online Payment | Initiate payments through a payment provider and verify payment status. |
| Order Tracking | Display current order status and progress. |
| Delivery Management | Assign deliveries and update delivery status. |

## 5. Actors
- Customer: browses menus, manages cart, places orders and tracks delivery.
- Restaurant administrator: manages restaurant information, menu and incoming orders.
- Delivery personnel: views assigned deliveries and updates their status.
- System administrator: manages platform access and operational health.

## 6. Non-functional Requirements
- Security: hashed passwords, JWT authentication, authorization, HTTPS and secure secret management.
- Reliability: validation, error handling, health checks and persistent storage.
- Scalability: support independent scaling of services where required.
- Maintainability: modular MVC structure, documentation and automated tests.
- Performance: efficient database queries, pagination and bounded request timeouts.
- Privacy: restrict access to personal information and delivery addresses.

## 7. Proposed Technology Stack
| Layer | Technology |
|---|---|
| Client | React.js / React Native |
| Backend | Node.js and Express.js |
| Architecture | MVC, Monolithic and Microservices |
| API | REST, JSON, JWT |
| Persistent storage | PostgreSQL |
| Version control | Git and GitHub |
| CI | GitHub Actions |
| Deployment | Docker, Docker Compose, Ubuntu |
| API testing | Postman |
| Diagrams | Draw.io |

## 8. Expected Outcome
A modular food ordering platform with a consistent public API, clear architecture documentation and a repeatable development and deployment workflow.

## 9. Implementation Scope
The current laboratory prototype implements user registration/login, menu management, order placement and order status updates through User, Menu and Order modules. It uses in-memory storage and supports cash-on-delivery as a demonstration. Restaurant listing, server-side cart management, online payment, independent tracking and delivery services, PostgreSQL, client UI and production deployment are proposed extensions, not completed features.
