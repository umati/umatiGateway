# See https://aka.ms/customizecontainer to learn how to customize your debug container and how Visual Studio uses this Dockerfile to build your images for faster debugging.

# This stage is used when running from VS in fast mode (Default for Debug configuration)
FROM mcr.microsoft.com/dotnet/aspnet:10.0.16 AS base
# hadolint ignore=DL3066
USER $APP_UID
WORKDIR /app
EXPOSE 8080
EXPOSE 8081


# This stage is used to build the service project
FROM mcr.microsoft.com/dotnet/sdk:10.0.405 AS build
ARG BUILD_CONFIGURATION=Release
ARG USE_NUGET_PUBSUB=false
WORKDIR /src
COPY . .
RUN dotnet restore "./umatiGateway/umatiGateway.csproj" -p:UseNuGetPubSub=$USE_NUGET_PUBSUB
WORKDIR "/src/umatiGateway"
RUN dotnet build "./umatiGateway.csproj" -c $BUILD_CONFIGURATION -o /app/build --no-restore -p:UseNuGetPubSub=$USE_NUGET_PUBSUB

# This stage is used to publish the service project to be copied to the final stage
FROM build AS publish
ARG BUILD_CONFIGURATION=Release
RUN dotnet publish "./umatiGateway.csproj" -c "$BUILD_CONFIGURATION" \
    -o /app/publish --no-restore /p:UseAppHost=true \
    -p:UseNuGetPubSub="$USE_NUGET_PUBSUB" \
    && sed -i 's|<WebUI url="[^"]*"></WebUI>|<WebUI url="http://0.0.0.0:8080"></WebUI>|' \
    /app/publish/umatiGatewayConfig.xml

# This stage is used in production or when running from VS in regular mode (Default when not using the Debug configuration)
FROM base AS final
WORKDIR /app
COPY --from=publish /app/publish .
ENTRYPOINT ["/app/umatiGateway"]

HEALTHCHECK --interval=30s --timeout=10s --start-period=10s --retries=3 \
  CMD ["curl", "--fail", "--silent", "http://localhost:8080"]
