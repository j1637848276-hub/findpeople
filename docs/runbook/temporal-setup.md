# Temporal Setup Runbook

Temporal is the long-running workflow engine for recruiting journeys and capture
DAGs. Every candidate journey will eventually be a Workflow; external side
effects such as LLM calls, database writes, messages and audit events must stay
inside Activities.

## Local startup

Start Temporal with the shared local Postgres container:

```bash
docker compose -f docker-compose.dev.yml up -d temporal temporal-ui
```

Create local namespaces:

```bash
bash infra/temporal/bootstrap.sh
```

Run the hello worker:

```bash
python services/recruit-flow-svc/src/recruit_flow_svc/main.py
```

Trigger the hello workflow from another terminal:

```bash
python scripts/temporal/start-hello.py
```

Expected output:

```text
Hello, world
```

Temporal Web UI is available at `http://localhost:8233`.

## ACK deployment

Use the official Temporal Helm chart with the values in
`infra/temporal/helm-values.yaml`:

```bash
helm repo add temporal https://go.temporal.io/helm-charts
helm repo update
helm upgrade --install temporal temporal/temporal \
  --namespace recruit \
  --create-namespace \
  -f infra/temporal/helm-values.yaml
```

The chart expects `temporal-db-secret` to contain the PolarDB password for the
`temporal` database user. Keep Temporal persistence databases separate from
business schemas:

```text
temporal
temporal_visibility
```

## Worker conventions

- Namespace defaults to `recruit`.
- Local task queue defaults to `recruit-flow-local`.
- Production task queues should follow ADR-0001: `<svc>-<env>`.
- Always pass `tenant_id`, `trace_id` and `langfuse_session_id` through shared
  Temporal context helpers.
- Do not use current time, randomness, file IO, network IO, database IO, or LLM
  calls inside workflow code. Put those in Activities.
