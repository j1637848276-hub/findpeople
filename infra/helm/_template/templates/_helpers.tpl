{{- define "findpeople-service.name" -}}
{{- default .Chart.Name .Values.nameOverride | trunc 63 | trimSuffix "-" -}}
{{- end -}}

{{- define "findpeople-service.fullname" -}}
{{- if .Values.fullnameOverride -}}
{{- .Values.fullnameOverride | trunc 63 | trimSuffix "-" -}}
{{- else -}}
{{- printf "%s-%s" .Release.Name (include "findpeople-service.name" .) | trunc 63 | trimSuffix "-" -}}
{{- end -}}
{{- end -}}

{{- define "findpeople-service.serviceAccountName" -}}
{{- if .Values.serviceAccount.create -}}
{{- default (include "findpeople-service.fullname" .) .Values.serviceAccount.name -}}
{{- else -}}
{{- default "default" .Values.serviceAccount.name -}}
{{- end -}}
{{- end -}}

{{- define "findpeople-service.secretName" -}}
{{- default (printf "%s-secret" (include "findpeople-service.fullname" .)) .Values.externalSecret.targetName -}}
{{- end -}}

{{- define "findpeople-service.labels" -}}
app.kubernetes.io/name: {{ include "findpeople-service.name" . }}
helm.sh/chart: {{ .Chart.Name }}-{{ .Chart.Version | replace "+" "_" }}
app.kubernetes.io/instance: {{ .Release.Name }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
app.kubernetes.io/part-of: findpeople
findpeople.io/environment: {{ .Values.global.environment | quote }}
{{- end -}}

{{- define "findpeople-service.selectorLabels" -}}
app.kubernetes.io/name: {{ include "findpeople-service.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
{{- end -}}
