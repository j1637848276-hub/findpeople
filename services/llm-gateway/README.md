# LiteLLM Gateway

This service packages the official LiteLLM proxy image with the FindPeople model
route config. Business services call this gateway through the OpenAI-compatible
API and must use route names such as `intent-classify` or `resume-screening`
instead of provider model IDs.

## Local start

Set local secrets in your shell or `.env` file:

```bash
export LITELLM_MASTER_KEY="replace-me"
export DASHSCOPE_API_KEY="replace-me"
export DASHSCOPE_API_BASE="https://dashscope.aliyuncs.com/compatible-mode/v1"
export DEEPSEEK_API_KEY="replace-me"
```

Start the gateway and Redis:

```bash
docker compose -f docker-compose.dev.yml up -d litellm
```

Smoke test:

```bash
curl http://localhost:4000/v1/chat/completions \
  -H "Authorization: Bearer ${LITELLM_MASTER_KEY}" \
  -H "Content-Type: application/json" \
  -d '{"model":"intent-classify","messages":[{"role":"user","content":"ping"}]}'
```

## ACK deploy

Secrets are resolved at runtime through External Secrets; do not put provider
keys or the LiteLLM master key in Git.

```bash
helm upgrade --install litellm infra/helm/litellm \
  --namespace recruit-platform \
  --create-namespace \
  --set-file config.inline=platform/litellm-config/config.yaml
```

The chart starts three replicas by default and enables HPA on CPU plus an RPS
pods metric. The RPS metric requires the cluster metrics adapter configured by
the observability stack.
