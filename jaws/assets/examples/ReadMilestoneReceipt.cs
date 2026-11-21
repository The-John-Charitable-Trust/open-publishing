// .NET file-based app: dotnet run ReadMilestoneReceipt.cs -- <installer/.local/jaws-step-<x>-acceptance.<environment>.generated.json>
// Reads a JAWS milestone receipt (Steps B to I). Read-only: it never approves,
// edits a receipt or starts the next step.
using System.Text.Json;

if (args.Length != 1)
{
    Console.Error.WriteLine("Provide the milestone receipt JSON path.");
    return 2;
}

try
{
    using var receipt = JsonDocument.Parse(File.ReadAllText(args[0]));
    var root = receipt.RootElement;
    var result = root.GetProperty("Result").GetString();
    Console.WriteLine($"Result: {result}");
    // Optional fields differ by step; print the ones this receipt contains.
    foreach (var name in new[] { "EnvironmentName", "LiveIncident", "SecondConversationRecorded", "CustomerInstallationAccepted" })
    {
        if (root.TryGetProperty(name, out var value))
            Console.WriteLine($"{name}: {(value.ValueKind == JsonValueKind.String ? value.GetString() : value.GetRawText())}");
    }
    return result == "PASS" ? 0 : 1;
}
catch (Exception error) when (error is IOException or UnauthorizedAccessException or JsonException or KeyNotFoundException or InvalidOperationException)
{
    Console.Error.WriteLine($"Cannot read milestone receipt: {error.Message}");
    return 2;
}
