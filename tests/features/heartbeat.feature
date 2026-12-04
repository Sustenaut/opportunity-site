Feature: The app's heartbeat metric
  The app writes its heartbeat to Cloud Monitoring as sustenaut-heartbeat, with no key, every
  CALL_LOG_METRIC_SECONDS. A credential, token or variable wired wrong fails only at run time,
  as a heartbeat missed or an app that doesn't start.

  Scenario: The heartbeat's credential acts as sustenaut-heartbeat, at the provider's audience
    When the credential in "k8s/heartbeat-credential.yaml" is read
    Then the result's "configmap" is "heartbeat-credential"
    And the result's "type" is "external_account"
    And the result's "audience" is "//iam.googleapis.com/projects/948171295184/locations/global/workloadIdentityPools/services/providers/sustenaut-k3s"
    And the result's "credential_source.file" is "/var/run/secrets/google/token"
    And the result's "service_account_impersonation_url" is "https://iamcredentials.googleapis.com/v1/projects/-/serviceAccounts/sustenaut-heartbeat@sustenaut.iam.gserviceaccount.com:generateAccessToken"

  Scenario: The app runs as app, with no API token, its Google token the provider's audience
    When the app Deployment in "k8s/app.yaml" is read
    Then the result's "serviceAccountName" is "app"
    And the result's "its account mounts an API token" is "false"
    And the result's "token audience" is "//iam.googleapis.com/projects/948171295184/locations/global/workloadIdentityPools/services/providers/sustenaut-k3s"

  Scenario: The app finds the token where the credential reads it, and the credential where its variable says
    When the app Deployment in "k8s/app.yaml" is read
    Then the result's "token at" is "/var/run/secrets/google/token"
    And the result's "the credential at" is "/etc/google/credential.json"
    And the result's "CALL_LOG_METRIC_CREDENTIAL_FILE" is "/etc/google/credential.json"
    And the result's "settings from" is "["settings"]"

  Scenario: The deploy walk asks that the app may act as sustenaut-heartbeat
    When the Workload Identity need of "app" in pubrules.json is read
    Then the result is:
      """
      {"type": "gcp.workload-identity", "account": "sustenaut-heartbeat", "project": "sustenaut", "serviceaccount": "app",
       "pool": "projects/948171295184/locations/global/workloadIdentityPools/services",
       "granted_in": "Sustenaut/shared-infra's infra/services-identity.tf"}
      """

  Scenario: Without CALL_LOG_METRIC_SECONDS there is no heartbeat, unset or empty
    When the default of CALL_LOG_METRIC_SECONDS and what the code does without it are read
    Then the result is:
      """
      {"version": 2, "names": ["CALL_LOG_METRIC_SECONDS", "CALL_LOG_DEADLINE_SECONDS"],
       "defaults": {"CALL_LOG_METRIC_SECONDS": null, "CALL_LOG_DEADLINE_SECONDS": null}, "deploy": "deploy.yml",
       "problems": [], "unset gives": null, "empty gives": null, "deploy.yml renders it": true}
      """

  Scenario: Without CALL_LOG_DEADLINE_SECONDS the call log keeps its two-minute cycle, unset or empty
    When the default of CALL_LOG_DEADLINE_SECONDS and what the code does without it are read
    Then the result is:
      """
      {"default": null, "unset gives": null, "empty gives": null, "deploy.yml renders it": true}
      """
