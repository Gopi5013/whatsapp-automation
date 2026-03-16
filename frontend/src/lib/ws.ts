import { API_BASE } from "./api";

export function wsUrl(path: string) {
  const url = new URL(API_BASE);
  url.protocol = url.protocol === "https:" ? "wss:" : "ws:";
  return `${url.protocol}//${url.host}${path}`;
}
