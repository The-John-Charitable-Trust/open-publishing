"""Educational hosting reference, NOT the deployed JAWS Supervisor.

Based on Microsoft Agent Framework's Foundry hosting pattern. This example has
no JAWS toolbox, approval, OBO, receipt or deployment implementation. Starting a
host and sending requests requires separate authorization and can incur usage.
Dependencies: agent-framework-foundry and azure-identity (not auto-installed).
"""
import os
from urllib.parse import urlparse


def main():
    endpoint = os.environ["FOUNDRY_PROJECT_ENDPOINT"]
    model = os.environ["AZURE_AI_MODEL_DEPLOYMENT_NAME"]
    client_id = os.environ["FOUNDRY_AGENT_INSTANCE_CLIENT_ID"]
    parsed = urlparse(endpoint)
    if parsed.scheme != "https" or not parsed.hostname or not model or not client_id:
        raise ValueError("HTTPS project endpoint, model and explicit identity are required")

    # Import only when intentionally starting the reference host.
    from agent_framework import Agent
    from agent_framework.foundry import FoundryChatClient, ResponsesHostServer
    from azure.identity import ManagedIdentityCredential

    # Workload identity is explicit. This is not delegated-user authorization.
    credential = ManagedIdentityCredential(client_id=client_id)
    agent = Agent(
        client=FoundryChatClient(
            project_endpoint=endpoint,
            model=model,
            credential=credential,
        ),
        instructions="Describe your configured capabilities accurately. No tools are configured.",
        default_options={"store": False},
    )
    ResponsesHostServer(agent=agent, history_source="agent_server").run()


if __name__ == "__main__":
    main()
