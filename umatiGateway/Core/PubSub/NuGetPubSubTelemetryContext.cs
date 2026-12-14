// SPDX-License-Identifier: Apache-2.0
#if NUGET_PUBSUB
using Microsoft.Extensions.Logging;
using Opc.Ua;

namespace umatiGateway.Core.PubSub
{
    /// <summary>
    /// Enables diagnostic logging for the upstream NuGet PubSub publisher.
    /// Logging is intentionally disabled until NLog integration is verified.
    /// </summary>
    internal sealed class NuGetPubSubTelemetryContext : TelemetryContextBase
    {
        internal static readonly ITelemetryContext Instance = new NuGetPubSubTelemetryContext();

        private static ILoggerFactory CreateLoggerFactory()
        {
            return Microsoft.Extensions.Logging.LoggerFactory.Create(builder =>
            {
                builder.SetMinimumLevel(LogLevel.Debug);
                builder.AddConsole();
            });
        }
        private NuGetPubSubTelemetryContext()
            : base(CreateLoggerFactory())
        {
        }
    }
}
#endif
