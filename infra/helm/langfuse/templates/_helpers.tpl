{{- define "findpeople-langfuse.name" -}}
{{- default .Chart.Name .Values.nameOverride | trunc 63 | trimSuffix "-" -}}
{{- end -}}

{{- define "findpeople-langfuse.fullname" -}}
{{- if .Values.fullnameOverride -}}
{{- .Values.fullnameOverride | trunc 63 | trimSuffix "-" -}}
{{- else -}}
{{- printf "%s-%s" .Release.Name (include "findpeople-langfuse.name" .) | trunc 63 | trimSuffix "-" -}}
{{- end -}}
{{- end -}}

{{- define "findpeople-langfuse.serviceAccountName" -}}
{{- if .Values.serviceAccount.create -}}
{{- default (include "findpeople-langfuse.fullname" .) .Values.serviceAccount.name -}}
{{- else -}}
{{- default "default" .Values.serviceAccount.name -}}
{{- end -}}
{{- end -}}

{{- define "findpeople-langfuse.secretName" -}}
{{- default (printf "%s-secret" (include "findpeople-langfuse.fullname" .)) .Values.externalSecret.targetName -}}
{{- end -}}

{{- define "findpeople-langfuse.labels" -}}
app.kubernetes.io/name: {{ include "findpeople-langfuse.name" . }}
helm.sh/chart: {{ .Chart.Name }}-{{ .Chart.Version | replace "+" "_" }}
app.kubernetes.io/instance: {{ .Release.Name }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
app.kubernetes.io/part-of: findpeople
findpeople.io/environment: {{ .Values.global.environment | quote }}
{{- end -}}

{{- define "findpeople-langfuse.webSelectorLabels" -}}
app.kubernetes.io/name: {{ include "findpeople-langfuse.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
app.kubernetes.io/component: web
{{- end -}}

{{- define "findpeople-langfuse.workerSelectorLabels" -}}
app.kubernetes.io/name: {{ include "findpeople-langfuse.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
app.kubernetes.io/component: worker
{{- end -}}

{{- define "findpeople-langfuse.clickhouseSelectorLabels" -}}
app.kubernetes.io/name: {{ include "findpeople-langfuse.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
app.kubernetes.io/component: clickhouse
{{- end -}}

{{- define "findpeople-langfuse.commonEnv" -}}
{{- range $key, $value := .Values.env }}
- name: {{ $key }}
  value: {{ $value | quote }}
{{- end }}
{{- if .Values.clickhouse.enabled }}
- name: CLICKHOUSE_MIGRATION_URL
  value: "clickhouse://{{ include "findpeople-langfuse.fullname" . }}-clickhouse:{{ .Values.clickhouse.service.nativePort }}"
- name: CLICKHOUSE_URL
  value: "http://{{ include "findpeople-langfuse.fullname" . }}-clickhouse:{{ .Values.clickhouse.service.httpPort }}"
{{- end }}
{{- end -}}

{{- define "findpeople-langfuse.envFromSecret" -}}
{{- if .Values.externalSecret.enabled }}
envFrom:
  - secretRef:
      name: {{ include "findpeople-langfuse.secretName" . }}
      optional: false
{{- end }}
{{- end -}}
