# Backend Organization Management Service

Hi there! 👋 This is a backend service I built to explore the challenges of **multi-tenant architecture**. The goal was to build a system that can manage organizations, admins, and safely handle data isolation using a production-ready stack.

I chose **Django** for its robust API capabilities and **MongoDB** because its flexible schema is perfect for tenancy where data structures might evolve differently for each organization.

## 🏗 System Architecture

The following diagram illustrates how the system handles requests and isolates data:

```mermaid
graph TD
    Client[Client / Frontend] -->|REST API over HTTP| Django[Django Backend Service]
    
    subgraph Docker Container: Web
        Django
        Auth[JWT Authentication]
        Mgr[Mongo Manager]
    end
    
    subgraph Docker Container: Database
        Mongod[(MongoDB Instance)]
    end
    
    Django -->|Connects via 'db' hostname| Mongod
    
    Mongod --> MasterDB[Master DB\n(Global Metadata)]
    Mongod --> Org1[Collection: org_tesla\n(Tenant Data)]
    Mongod --> Org2[Collection: org_spacex\n(Tenant Data)]
    
    style Django fill:#4ade80,stroke:#000,color:#fff
    style Mongod fill:#60a5fa,stroke:#000,color:#fff
```

## 🧠 Why This Architecture?

Creating a multi-tenant system is always a tradeoff between **isolation** and **complexity**.

I went with the **Collection-per-Tenant** pattern.
-   **Why?** It felt like the safest middle ground. If I put everyone in one big collection (`WHERE org_id = X`), a single bad query could leak data. If I made a separate Database for each tenant, the overhead would be massive.
-   **The Result:** Every time a new org (e.g., "Tesla") signs up, the system automatically spins up a dedicated collection `org_tesla`. It feels cleaner, safer, and much easier to manage.

## 🛠 Challenges I Faced (Real Talk)

It wasn't all smooth sailing. Here are a few things that actually tripped me up during development:

1.  **The "Rename" Problem:**
    I thought renaming an organization would be a simple `UPDATE` query. Nope. Since the collection name is based on the organization name (`org_tesla`), renaming the org to "SpaceX" meant I actually had to **migrate** all their data to a new collection (`org_spacex`). I implemented a `rename_organization_collection` service that handles this atomically (using MongoDB's `rename` feature) so we don't loose data.

2.  **Authentication Context (No SQL Users):**
    Standard Django auth assumes you are using SQL tables for Users. But here, everything is in Mongo. I had to write a **Custom JWT Authentication** backend that validates tokens and embeds the `organization_name` right into the user context, avoiding unnecessary DB lookups on every request.

3.  **Strict Authorization:**
    It wasn't enough to just login. I had to ensure that an Admin from "Org A" couldn't delete "Org B". I built a custom permission class `IsOrganizationAdmin` that checks the JWT against the request body to enforce this strict boundary.

## ⚖️ Trade-offs

-   **Complexity:** The dynamic collection creation adds a layer of abstraction. You can't just run `python manage.py migrate` and see everything. You have to trust the `MongoManager` utility.
-   **Namespace Limits:** MongoDB allows thousands of collections, but at massive scale (100k+ tenants), this might hit limits. I'd need to introduce sharding or a "Shared Collection" hybrid approach for that scale.

## 🚀 How to Run (Beginner Friendly)

I've Dockerized everything so it "just works" without needing to install Python or Mongo locally.

### 1. Clone the repo
```bash
git clone <repo_url>
cd org-management-django
```

### 2. Spin it up
Run the following command to build the containers and start the server:

```bash
docker-compose up --build
```
> **Note**: This runs Django in `runserver` (Development Mode) so you can see logs and errors directly. API runs at `http://localhost:8000`.

### 3. Verify it works
Open your browser or Postman and check the API:
-   **URL**: `http://localhost:8000/api/org/get?organization_name=Test`
-   (It should return a 404, which means it's working!)

### 4. Run Tests
I wrote a comprehensive test suite that simulates failures to ensure security. Run it inside the container:

```bash
# Open a new terminal tab
docker-compose exec web python manage.py test tests
```

You should see: `Run 8 tests... OK`

## 📝 Developer Notes

**What surprised me:**
How easy it was to connect Django to Mongo using `pymongo`. I didn't need a heavy ODM like MongoEngine; writing a simple wrapper class `MongoManager` gave me full control over the dynamic collections.

**What I'd improve with more time:**
-   **Async Support**: Django is synchronous. For high-throughput I/O, I'd explore **Django Ninja** or **FastAPI**.
-   **Caching**: Organization lookups are frequent; caching the `master_db` results in Redis would check latency significantly.

---

*Created by:* [Your Name]
*Role:* Backend Engineer
