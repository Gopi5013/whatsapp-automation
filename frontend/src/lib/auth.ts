export type Role = "driver" | "admin";

function key(role: Role) {
  return `token:${role}`;
}

export function setToken(role: Role, token: string) {
  localStorage.setItem(key(role), token);
}

export function getToken(role: Role) {
  return localStorage.getItem(key(role)) ?? "";
}

export function clearToken(role: Role) {
  localStorage.removeItem(key(role));
}

