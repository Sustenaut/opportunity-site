"""Steps for features/heartbeat.feature: how the app's heartbeat metric is wired, from the
repository's variable and the pod's identity to what integrations.heartbeat reads."""

from __future__ import annotations

import json
from pathlib import Path

from integrations.heartbeat import SECONDS_VARIABLE, seconds_from
from pubrules.variables import block_problems
from pytest_bdd import parsers, scenarios, when

from manifests import ROOT, credential, documents, found, mounts_api_token, token_volume

scenarios(str(Path(__file__).resolve().parent / "features" / "heartbeat.feature"))


def pubrules_json() -> dict:
    return json.loads((ROOT / "pubrules.json").read_text(encoding="utf-8"))


@when(parsers.parse('the credential in "{path}" is read'))
def credential_read(ctx, path):
    ctx.attempt(lambda: credential(path))


@when(parsers.parse('the app Deployment in "{path}" is read'))
def deployment_read(ctx, path):
    def read():
        spec = next(d for d in documents(path) if d["kind"] == "Deployment")["spec"]["template"]["spec"]
        (app,) = spec["containers"]
        # The pod's other projected token is storage's.
        google = {**spec, "volumes": [v for v in spec["volumes"] if v["name"] != "storage-token"]}
        return {"serviceAccountName": spec["serviceAccountName"],
                "its account mounts an API token": mounts_api_token(spec["serviceAccountName"]),
                "token audience": token_volume(google)["audience"],
                "settings from": [e["configMapRef"]["name"] for e in app["envFrom"]],
                **found(google, app, "heartbeat-credential")}
    ctx.attempt(read)


@when(parsers.parse('the Workload Identity need of "{account}" in pubrules.json is read'))
def need_read(ctx, account):
    def read():
        (need,) = [n for n in pubrules_json()["deploy"]["needs"]
                   if n["type"] == "gcp.workload-identity" and n["serviceaccount"] == account]
        return need
    ctx.attempt(read)


@when("the default of CALL_LOG_DEADLINE_SECONDS and what the code does without it are read")
def deadline_default_read(ctx):
    from integrations.storage_sink import DEADLINE_VARIABLE, seconds

    def read():
        block = pubrules_json()["variables"]
        deploy = (ROOT / ".github" / "workflows" / "deploy.yml").read_text(encoding="utf-8")
        return {"default": block["defaults"][DEADLINE_VARIABLE], "unset gives": seconds(DEADLINE_VARIABLE, {}),
                "empty gives": seconds(DEADLINE_VARIABLE, {DEADLINE_VARIABLE: ""}),
                "deploy.yml renders it": f'"{DEADLINE_VARIABLE}=$(var {DEADLINE_VARIABLE})"' in deploy}
    ctx.attempt(read)


@when("the default of CALL_LOG_METRIC_SECONDS and what the code does without it are read")
def default_read(ctx):
    def read():
        block = pubrules_json()["variables"]
        deploy = (ROOT / ".github" / "workflows" / "deploy.yml").read_text(encoding="utf-8")
        return {**block, "problems": block_problems(block),
                "unset gives": seconds_from({}), "empty gives": seconds_from({SECONDS_VARIABLE: ""}),
                "deploy.yml renders it": f'"{SECONDS_VARIABLE}=$(var {SECONDS_VARIABLE})"' in deploy}
    ctx.attempt(read)
