# recruit-flow-svc

Temporal worker service for FindPeople recruitment workflows.

Current scope is the S0 hello-world smoke workflow only:

```bash
python services/recruit-flow-svc/src/recruit_flow_svc/main.py
python scripts/temporal/start-hello.py
```

Defaults:

- Temporal address: `localhost:7233`
- Temporal namespace: `recruit`
- Task queue: `recruit-flow-local`

Workflow code must stay deterministic. Any IO, current time, random data, LLM
call, database write, or message send belongs in an Activity.
