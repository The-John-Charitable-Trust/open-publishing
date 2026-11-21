// .NET 10 file-based app: dotnet run ReadStepAReport.cs -- <report.generated.json>
using System.Text.Json;

if (args.Length != 1)
{
    Console.Error.WriteLine("Provide the Step A JSON report path.");
    return 2;
}

try
{
    using var report = JsonDocument.Parse(File.ReadAllText(args[0]));
    var root = report.RootElement;
    var result = root.GetProperty("Result").GetString();
    Console.WriteLine($"Step A: {result}");
    foreach (var check in root.GetProperty("Checks").EnumerateArray())
        Console.WriteLine($"{check.GetProperty("Name").GetString()}: {check.GetProperty("Result").GetString()}");
    // This example reads evidence; it neither approves nor launches Step B.
    return result == "PASS" ? 0 : 1;
}
catch (Exception error) when (error is IOException or UnauthorizedAccessException or JsonException or KeyNotFoundException or InvalidOperationException)
{
    Console.Error.WriteLine($"Cannot read Step A report: {error.Message}");
    return 2;
}
