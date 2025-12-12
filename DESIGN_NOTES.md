# 🏗 Engineering Design Notes

This document captures the architectural decisions, trade-offs, and internal logic for the Organization Management Service.

## 1. Core Problem Statement
**Goal:** Build a multi-tenant backend where each organization's data is strictly isolated.
**Constraint:** Must work seamlessly with MongoDB and handle dynamic provisioning of resources.

---

## 2. Multi-Tenancy Strategy: "Collection-per-Tenant"

### The Decision Matrix
I evaluated three common patterns for MongoDB multi-tenancy:

| Strategy | Pros | Cons | Verdict |
| :--- | :--- | :--- | :--- |
| **Row-Level (`org_id` column)** | Simple queries, easy deployment. | **Data Leak Risk:** One missing `WHERE` clause exposes data. Hard to backup/restore single tenant. | ❌ Rejected |
| **Database-per-Tenant** | Perfect isolation, easy backups. | **Resource Heavy:** Thousands of open file descriptors. Overhead on connection pooling. | ❌ Rejected (Overkill) |
| **Collection-per-Tenant** | Good balance. Logical isolation. O(1) drop/cleanup. | Application logic handles routing. Renaming is complex. | ✅ **Selected** |

### Implementation
-   **Namespace:** `org_<sanitized_name>` (e.g., `org_tesla`, `org_spacex`).
-   **Routing:** The `MongoManager` utility dynamically routes queries to the correct collection based on the context.

---

## 3. Data Consistency & Atomic Operations

### The "Rename" Challenge
Renaming an organization requires changing the underlying collection name to maintain consistency.
-   **Problem:** What if the rename fails halfway?
-   **Solution:** MongoDB's `renameCollection` is atomic within the same database.
    -   *Step 1:* Verify new name doesn't exist.
    -   *Step 2:* `db.adminCommand({ renameCollection: old, to: new })`
    -   *Step 3:* Update metadata in `master_db`.
    -   *Result:* Zero downtime migration.

---

## 4. Security Architecture

### Authentication (Stateless JWT)
Since we are bypassing Django's SQL `User` model, we needed a custom Auth backend.
-   **Token Payload:**
    ```json
    {
      "sub": "admin_id",
      "email": "admin@test.com",
      "organization_name": "Tesla",
      "exp": 1234567890
    }
    ```
-   **Why embed Org Name?**
    To avoid a database lookup on every single request. The token itself proves *membership*.

### Authorization (Permission Classes)
We implemented `IsOrganizationAdmin` in `permissions.py`.
-   **Logic:**
    1.  Parse JWT -> Get `user.organization_name`.
    2.  Parse Request Body -> Get `target_organization`.
    3.  `if user.org != target.org: raise 403 Forbidden`.
-   **Effect:** Prevents Cross-Tenant Access Attacks (IDOR).

---

## 5. Scalability Roadmap

### Phase 1: Current State
-   **Capacity:** ~5,000 Organizations.
-   **Bottleneck:** Single MongoDB Replica Set.
-   **Action:** Vertical Scaling (More RAM/CPU).

### Phase 2: Sharding (The Next Step)
When collection count exceeds ~10k:
-   **Strategy:** Enable MongoDB Sharding.
-   **Shard Key:** `organization_name`.
-   **Effect:** Distributes tenants across multiple physical servers.

### Phase 3: Hybrid (Enterprise Tier)
-   **Small Tenants:** Grouped into a single "Shared Collection" (`org_id` indexed).
-   **Large Tenants:** Dedicated Clusters.

---

## 6. Development Philosophy
-   **Docker First:** Development environment exactly mirrors production networking.
-   **Service Layer Pattern:** Business logic (e.g., "Create Org") lives in `services.py`, NOT in Views or Models. This makes unit testing easier.
