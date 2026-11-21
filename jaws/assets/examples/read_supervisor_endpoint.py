"""Python 3 counterpart of ReadSupervisorEndpoint.cs (requires azure-identity).

Set JAWS_SUPERVISOR_URL to the Supervisor agent URL for your saved project.
Uses your existing Azure CLI sign-in. Read-only: it does not publish anything.
"""
import json
import os
from urllib.request import HTTPRedirectHandler, Request, build_opener

from azure.identity import AzureCliCredential


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def main():
    url = os.environ.get("JAWS_SUPERVISOR_URL")
    if not url:
        raise SystemExit("Set JAWS_SUPERVISOR_URL.")
    token = AzureCliCredential().get_token("https://ai.azure.com/.default")
    request = Request(url, headers={"Authorization": "Bearer " + token.token})
    with build_opener(NoRedirect()).open(request, timeout=30) as response:
        print(json.dumps(json.load(response)["agent_endpoint"], indent=2))


if __name__ == "__main__":
    main()
