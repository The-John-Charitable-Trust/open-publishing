// .NET file-based app: dotnet run ReadServiceNowIncident.cs
// Reads the Step I incident from ServiceNow by its JAWS correlation ID, using the
// same contract as the JAWS ServiceNow tools: OAuth client credentials at
// /oauth_token.do, then a GET on the Table API. Read-only: it never creates or
// updates an incident. Never print or log the token or client secret.
// Environment: SERVICENOW_URL (https://<instance>.service-now.com/),
// SERVICENOW_CLIENT_ID, SERVICENOW_CLIENT_SECRET, JAWS_CORRELATION_ID.
using System.Net.Http.Headers;
using System.Text.Json;

string Require(string name) => Environment.GetEnvironmentVariable(name) is { Length: > 0 } value
    ? value : throw new InvalidOperationException($"Set {name}.");

var baseUri = new Uri(Require("SERVICENOW_URL"));
if (baseUri.Scheme != Uri.UriSchemeHttps) throw new InvalidOperationException("SERVICENOW_URL must use HTTPS.");
using var http = new HttpClient(new HttpClientHandler { AllowAutoRedirect = false }) { Timeout = TimeSpan.FromSeconds(30) };

using var tokenRequest = new HttpRequestMessage(HttpMethod.Post, new Uri(baseUri, "/oauth_token.do"))
{
    Content = new FormUrlEncodedContent(new Dictionary<string, string>
    {
        ["grant_type"] = "client_credentials",
        ["client_id"] = Require("SERVICENOW_CLIENT_ID"),
        ["client_secret"] = Require("SERVICENOW_CLIENT_SECRET"),
    }),
};
using var tokenResponse = await http.SendAsync(tokenRequest);
tokenResponse.EnsureSuccessStatusCode();
using var tokenJson = JsonDocument.Parse(await tokenResponse.Content.ReadAsStringAsync());
var accessToken = tokenJson.RootElement.GetProperty("access_token").GetString();

var query = Uri.EscapeDataString($"correlation_id={Require("JAWS_CORRELATION_ID")}");
using var lookup = new HttpRequestMessage(HttpMethod.Get,
    new Uri(baseUri, $"/api/now/table/incident?sysparm_limit=1&sysparm_fields=number,short_description,correlation_id&sysparm_query={query}"));
lookup.Headers.Authorization = new AuthenticationHeaderValue("Bearer", accessToken);
using var response = await http.SendAsync(lookup);
response.EnsureSuccessStatusCode();
using var incidents = JsonDocument.Parse(await response.Content.ReadAsStringAsync());
foreach (var incident in incidents.RootElement.GetProperty("result").EnumerateArray())
    Console.WriteLine($"{incident.GetProperty("number").GetString()}: {incident.GetProperty("short_description").GetString()}");
