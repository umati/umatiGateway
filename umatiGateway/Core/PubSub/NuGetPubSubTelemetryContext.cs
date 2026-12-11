// SPDX-License-Identifier: Apache-2.0
#if NUGET_PUBSUB
using Microsoft.Extensions.Logging.Abstractions;
using Opc.Ua;

namespace umatiGateway.Core.PubSub
{
    /// <summary>
    /// Minimal telemetry adapter for the official PubSub NuGet feasibility build.
    /// Logging is intentionally disabled until NLog integration is verified.
    /// </summary>
    internal sealed class NuGetPubSubTelemetryContext : TelemetryContextBase
    {
        internal static readonly ITelemetryContext Instance = new NuGetPubSubTelemetryContext();

        private NuGetPubSubTelemetryContext()
            : base(NullLoggerFactory.Instance)
        {
        }
    }
}
#endif
