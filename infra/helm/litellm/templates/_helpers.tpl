{{- define "findpeople-litellm.name" -}}
{{- default .Chart.Name .Values.nameOverride | trunc 63 | trimSuffix "-" -}}
{{- end -}}

{{- define "findpeople-litellm.fullname" -}}
{{- if .Values.fullnameOverride -}}
{{- .Values.fullnameOverride | trunc 63 | trimSuffix "-" -}}
{{- else -}}
{{- printf "%s-%s" .Release.Name (include "findpeople-litellm.name" .) | trunc 63 | trimSuffix "-" -}}
{{- end -}}
{{- end -}}

{{- define "findpeople-litellm.serviceAccountName" -}}
{{- if .Values.serviceAccount.create -}}
{{- default (include "findpeople-litellm.fullname" .) .Values.serviceAccount.name -}}
{{- else -}}
{{- default "default" .Values.serviceAccount.name -}}
{{- end -}}
{{- end -}}

{{- define "findpeople-litellm.secretName" -}}
{{- default (printf "%s-secret" (include "findpeople-litellm.fullname" .)) .Values.externalSecret.targetName -}}
{{- end -}}

{{- define "findpeople-litellm.labels" -}}
app.kubernetes.io/name: {{ include "findpeople-litellm.name" . }}
helm.sh/chart: {{ .Chart.Name }}-{{ .Chart.Version | replace "+" "_" }}
app.kubernetes.io/instance: {{ .Release.Name }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
app.kubernetes.io/part-of: findpeople
findpeople.io/environment: {{ .Values.global.environment | quote }}
{{- end -}}

{{- define "findpeople-litellm.selectorLabels" -}}
app.kubernetes.io/name: {{ include "findpeople-litellm.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
{{- end -}}
