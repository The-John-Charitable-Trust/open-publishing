// .NET file-based app (reference example; requires the Azure.Identity package):
//   dotnet run ReadSupervisorEndpoint.cs
// Set JAWS_SUPERVISOR_URL to the Supervisor agent URL for your saved project.
// Uses your existing Azure CLI sign-in. Read-only: it does not publish anything.
#:package Azure.Identity@1.*
using System.Net.Http.Headers;
using System.Text.Json;
using Azure.Core;
using Azure.Identity;

var url = Environment.GetEnvironmentVariable("JAWS_SUPERVISOR_URL")
    ?? throw new InvalidOperationException("Set JAWS_SUPERVISOR_URL.");
var token = await new AzureCliCredential().GetTokenAsync(
    new TokenRequestContext(new[] { "https://ai.azure.com/.default" }));
using var http = new HttpClient(new HttpClientHandler { AllowAutoRedirect = false })
    { Timeout = TimeSpan.FromSeconds(30) };
http.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", token.Token);
using var response = await http.GetAsync(url);
response.EnsureSuccessStatusCode();
using var agent = JsonDocument.Parse(await response.Content.ReadAsStringAsync());
Console.WriteLine(agent.RootElement.GetProperty("agent_endpoint").GetRawText());
