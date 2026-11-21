"""Python 3 counterpart of ReadServiceNowIncident.cs (standard library only).

Reads the Step I incident from ServiceNow by its JAWS correlation ID, using the
same contract as the JAWS ServiceNow tools: OAuth client credentials at
/oauth_token.do, then a GET on the Table API. Read-only: it never creates or
updates an incident. Never print or log the token or client secret.
Environment: SERVICENOW_URL (https://<instance>.service-now.com/),
SERVICENOW_CLIENT_ID, SERVICENOW_CLIENT_SECRET, JAWS_CORRELATION_ID.
"""
import json
import os
from urllib.parse import quote, urlencode, urljoin, urlparse
from urllib.request import HTTPRedirectHandler, Request, build_opener


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def require(name):
    value = os.environ.get(name)
    if not value:
        raise SystemExit(f"Set {name}.")
    return value


def main():
    base_url = require("SERVICENOW_URL")
    if urlparse(base_url).scheme != "https":
        raise SystemExit("SERVICENOW_URL must use HTTPS.")
    opener = build_opener(NoRedirect())

    form = urlencode({
        "grant_type": "client_credentials",
        "client_id": require("SERVICENOW_CLIENT_ID"),
        "client_secret": require("SERVICENOW_CLIENT_SECRET"),
    }).encode()
    token_request = Request(urljoin(base_url, "/oauth_token.do"), data=form, method="POST",
                            headers={"Content-Type": "application/x-www-form-urlencoded"})
    with opener.open(token_request, timeout=30) as response:
        access_token = json.load(response)["access_token"]

    query = quote(f"correlation_id={require('JAWS_CORRELATION_ID')}", safe="")
    lookup = Request(
        urljoin(base_url, "/api/now/table/incident?sysparm_limit=1"
                f"&sysparm_fields=number,short_description,correlation_id&sysparm_query={query}"),
        headers={"Authorization": f"Bearer {access_token}", "Accept": "application/json"})
    with opener.open(lookup, timeout=30) as response:
        for incident in json.load(response)["result"]:
            print(f"{incident['number']}: {incident['short_description']}")


if __name__ == "__main__":
    main()
