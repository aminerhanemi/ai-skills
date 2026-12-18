# Changelog

## software-architecture 0.1.1 (2026-12-18)

`architecture-characteristics`, after a first test on a real mobile app (Expo / React Native, offline, real-time audio):

- **System type first.** Discover and Review now start by identifying the system type (server, client app, real-time/media, pipeline, embedded), which changes which characteristics are likely.
- **Client apps and real-time.** New catalog section (responsiveness, resource efficiency, on-device data durability, offline capability, timing accuracy, platform portability), matching discovery questions and requirement phrases.
- **Review statuses.** Each characteristic is classified as Supported, Unverified, Gap, Drift or Over-built. "Unverified" (structure looks right, never measured) is kept apart from real gaps.
- **Spec vs code drift** is now an explicit review step, and Review reads specs linked from the README.
- **Existing guards.** Reviews list the fitness functions already in place, and the template has a section for them.
- **Review is read-only** unless the user asks for files to be written.
- **Fitness functions.** Client-app checks (frame rate, memory, kill-mid-write, loopback timing, no-network rule), mobile and web tools, an ESLint `no-restricted-imports` layer rule, and guidance for checks that need a real device.

## software-architecture 0.1.0 (2026-12-18)

- First release with the `architecture-characteristics` skill.
