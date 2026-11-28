import { createHash } from "node:crypto";

export const PASEO_BROWSER_HOST_PARTITION_PREFIX = "persist:paseo-browser-host-";

const HOST_PARTITION_PATTERN =
  /^persist:paseo-browser-host-[0-9a-f]{16}(?:-profile-[0-9a-f]{32})?$/;

export function getHostBrowserProxyPartition(
  serverId: string,
  localPartition = "persist:paseo-browser",
): string {
  const normalized = serverId.trim();
  if (!normalized) {
    throw new Error("Host serverId is required to derive a browser proxy partition");
  }
  const digest = createHash("sha256").update(normalized, "utf8").digest("hex").slice(0, 16);
  const host = `${PASEO_BROWSER_HOST_PARTITION_PREFIX}${digest}`;
  if (localPartition === "persist:paseo-browser") return host;
  const profile = createHash("sha256").update(localPartition, "utf8").digest("hex").slice(0, 32);
  return `${host}-profile-${profile}`;
}

export function isHostBrowserProxyPartition(partition: string | undefined): partition is string {
  return typeof partition === "string" && HOST_PARTITION_PATTERN.test(partition);
}
