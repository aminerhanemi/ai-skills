# Diagrams as code: patterns

The examples use a generic library-loan system. Replace names and technologies.

## Mermaid: shared style
Paste at the top of Mermaid flowcharts so every diagram looks the same:

```
%% Conventions: solid = synchronous, dashed = asynchronous, cylinder = data store,
%% grey = external system, dashed boundary = deployable unit or quantum.
classDef person fill:#dbe9f6,stroke:#1f4e79,color:#000
classDef system fill:#1f4e79,stroke:#0b2a45,color:#fff
classDef container fill:#2e75b6,stroke:#1f4e79,color:#fff
classDef store fill:#d9e2f3,stroke:#1f4e79,color:#000
classDef external fill:#e7e6e6,stroke:#7f7f7f,color:#000
```

## System context (C4 level 1)
```mermaid
flowchart LR
  %% Title: Context — Library loans system
  classDef person fill:#dbe9f6,stroke:#1f4e79,color:#000
  classDef system fill:#1f4e79,stroke:#0b2a45,color:#fff
  classDef external fill:#e7e6e6,stroke:#7f7f7f,color:#000

  member([Member<br/>borrows and reserves books]):::person
  librarian([Librarian<br/>manages loans and stock]):::person
  loans[Library loans system<br/>loans, reservations, reminders]:::system
  email[Email provider<br/>external, SLA 99.9%]:::external
  payments[Payment provider<br/>external]:::external

  member -- "searches, reserves, renews" --> loans
  librarian -- "checks books in and out" --> loans
  loans -. "sends reminders (async)" .-> email
  loans -- "charges late fees" --> payments
```

## Containers (C4 level 2)
```mermaid
flowchart LR
  %% Title: Containers — Library loans system
  classDef person fill:#dbe9f6,stroke:#1f4e79,color:#000
  classDef container fill:#2e75b6,stroke:#1f4e79,color:#fff
  classDef store fill:#d9e2f3,stroke:#1f4e79,color:#000
  classDef external fill:#e7e6e6,stroke:#7f7f7f,color:#000

  member([Member]):::person
  subgraph sys [Library loans system]
    web[Web app<br/>TypeScript, React]:::container
    api[Loans API<br/>Go]:::container
    worker[Reminder worker<br/>Go]:::container
    db[(Loans database<br/>PostgreSQL)]:::store
    queue[[Reminder queue<br/>RabbitMQ]]:::store
  end
  email[Email provider]:::external

  member -- "uses (HTTPS)" --> web
  web -- "JSON over HTTPS" --> api
  api -- "reads, writes (SQL)" --> db
  api -. "LoanDue events" .-> queue
  queue -. "consumes" .-> worker
  worker -- "sends email (HTTPS)" --> email
```

## Components (C4 level 3) inside one container
```mermaid
flowchart TB
  %% Title: Components — Loans API
  subgraph api [Loans API]
    search[CatalogSearch]
    loans[Loans<br/>check out, check in, renew]
    res[Reservations]
    fees[Fees]
  end
  db[(Loans database)]
  loans -- "creates fee on late return" --> fees
  res -- "checks availability" --> loans
  search & loans & res & fees -- "SQL" --> db
```

## Quanta (deployable units with their characteristics)
```mermaid
flowchart LR
  %% Title: Quanta — Library loans system
  subgraph q1 [Quantum A: member-facing, elasticity + availability]
    web[Web app]
    api[Loans API]
    db[(Loans DB)]
  end
  subgraph q2 [Quantum B: background, reliability]
    worker[Reminder worker]
  end
  api -. "LoanDue events" .-> worker
  style q1 stroke-dasharray: 5 5
  style q2 stroke-dasharray: 5 5
```

## Workflow (sequence)
```mermaid
sequenceDiagram
  title Workflow — Return a late book
  actor L as Librarian
  participant API as Loans API
  participant DB as Loans DB
  participant Q as Reminder queue
  L->>API: check in book 123
  API->>DB: close loan, compute days late
  API->>DB: create late fee
  API--)Q: FeeCharged event (async)
  API-->>L: receipt with fee
```
In sequence diagrams `->>` is a synchronous call, `--)` an asynchronous message, `-->>` a reply.

## Legend block
Add as a small subgraph when shapes or line styles aren't obvious:
```mermaid
flowchart LR
  subgraph Key
    a[Deployable unit] -- "synchronous call" --> b[(Data store)]
    c[Service] -. "asynchronous message" .-> d[[Queue]]
  end
```

## C4-PlantUML
```plantuml
@startuml
!include https://raw.githubusercontent.com/plantuml-stdlib/C4-PlantUML/master/C4_Container.puml
title Containers — Library loans system
Person(member, "Member")
System_Boundary(s, "Library loans system") {
  Container(web, "Web app", "TypeScript, React")
  Container(api, "Loans API", "Go")
  ContainerDb(db, "Loans database", "PostgreSQL")
  ContainerQueue(q, "Reminder queue", "RabbitMQ")
}
Rel(member, web, "Uses", "HTTPS")
Rel(web, api, "Calls", "JSON/HTTPS")
Rel(api, db, "Reads/writes", "SQL")
Rel_R(api, q, "Publishes LoanDue", "async")
SHOW_LEGEND()
@enduml
```
Pin the include to a released tag or vendor the file if the build must not depend on the network.

## Structurizr DSL
```
workspace "Library loans" {
  model {
    member = person "Member"
    loans = softwareSystem "Library loans system" {
      web = container "Web app" "" "TypeScript, React"
      api = container "Loans API" "" "Go"
      db = container "Loans database" "" "PostgreSQL" "Database"
    }
    member -> web "Uses"
    web -> api "Calls" "JSON/HTTPS"
    api -> db "Reads/writes" "SQL"
  }
  views {
    systemContext loans { include * autolayout lr }
    container loans { include * autolayout lr }
    styles { element "Database" { shape Cylinder } }
  }
}
```

## Common mistakes
- Boxes without technology labels at container level.
- Arrows without labels ("what flows here?").
- Mixing levels: classes next to whole systems.
- Every link drawn the same way although some are queues.
- One giant diagram for everything; split by view.
- Color that carries meaning without a key.
