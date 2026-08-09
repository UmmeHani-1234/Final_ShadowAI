# Database-ready architecture

The current command center reads validated local ML artifacts through `ArtifactService`.
Future PostgreSQL integration should implement the same retrieval methods (`current`,
`history`, `regional`, and `metrics`) rather than exposing database details to React.

`schema.sql` is a forward-looking schema only; PostgreSQL is not required for the local run.
