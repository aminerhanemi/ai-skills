# Connascence: how strongly are two pieces of code tied?

Two pieces of code are **connascent** if changing one forces you to change the other to keep the system correct. Coupling counts tell you *how many* connections; connascence tells you *what kind*, and so how expensive each connection is.

## The forms, weakest to strongest

### Static (visible in the source)
| Form | Both sides must agree on… | Smell | Refactor toward |
|---|---|---|---|
| **Name** | the name of something | (normal and desirable; rename tools handle it) | – |
| **Type** | the type of something | (normal in typed code) | – |
| **Meaning / convention** | what a raw value means | magic numbers or strings: `status == 3`, `"PENDING"` repeated in two modules, `-1` meaning "none" | a named constant or enum (→ name) |
| **Position** | the order of values | long positional parameter lists, tuples or arrays read by index, CSV columns read by position | named parameters, a parameter object or record (→ name) |
| **Algorithm** | the same algorithm | the same hashing, encoding, rounding or validation written twice (client and server, two services) | one shared implementation or a published spec with conformance tests |

### Dynamic (visible only when running)
| Form | Both sides must agree on… | Smell | Refactor toward |
|---|---|---|---|
| **Execution** | the order of calls | "call `init()` before `send()`", setters that must run before a method | constructor or builder that makes invalid order impossible |
| **Timing** | when things happen | race conditions, sleeps to wait for another component, assumptions that a callback has fired | explicit synchronization, events, idempotent handlers |
| **Values** | several values changing together | invariants spread over fields (four corners of a rectangle); the same value stored in several databases that must update together | one owner of the value, derive the rest; in distributed systems, avoid needing an atomic update across stores |
| **Identity** | referring to the same instance | two components sharing and mutating one object, queue or cache | pass copies or messages; give the shared thing one owner |

Prefer static over dynamic forms: tools can find and fix static ones; dynamic ones hide until production.

## Three properties
- **Strength:** the position in the tables above. Stronger = harder to refactor.
- **Locality:** how far apart the two pieces are (same function → same module → different modules → different services). Strong connascence is acceptable close together and dangerous far apart.
- **Degree:** how many pieces are involved. Three call sites is a nuisance; three hundred is a migration.

## Rules
1. **Rule of degree:** convert strong forms into weaker ones.
2. **Rule of locality:** the farther apart two pieces are, the weaker their connascence must be.
3. Break the system into encapsulated parts; keep strong connascence *inside* them and only weak connascence *across* their boundaries.

## Review prompts
- Is the same literal value meaningful in more than one module?
- Does a cross-module call take more than three positional arguments of compatible types?
- Is any algorithm implemented twice because two parts must produce identical results?
- Must callers call things in a particular order to avoid a bug?
- Do two modules or services read and write the same mutable data?
- Would changing this value or format require a coordinated release of several deployables? (That is connascence across the strongest boundary there is.)

## Beyond code: distributed systems
Across services, the question that matters most is **synchronous vs asynchronous** communication. A synchronous call ties the caller's availability and performance to the callee's for the length of the call. An asynchronous message lets them differ. Classic connascence doesn't name this, so state it explicitly in reviews of distributed code.
