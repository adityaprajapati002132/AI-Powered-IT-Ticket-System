let refreshing;
export async function api(
  path,
  body,
  method = body ? "POST" : "GET",
  retry = true,
) {
  const session = JSON.parse(sessionStorage.getItem("desk") || "{}");
  const auth = !["login", "register", "refresh", "logout"].includes(path);
  const headers = { "Content-Type": "application/json" };
  if (session.access && auth)
    headers.Authorization = "Bearer " + session.access;
  const response = await fetch("/api/" + path + "/", {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  });
  if (response.status === 401 && auth && retry && session.refresh) {
    try {
      refreshing ??= api("refresh", { refresh: session.refresh });
      const token = await refreshing;
      if (
        JSON.parse(sessionStorage.getItem("desk") || "{}").refresh !==
        session.refresh
      )
        throw Error("Session changed");
      sessionStorage.setItem("desk", JSON.stringify({ ...session, ...token }));
    } catch {
      sessionStorage.removeItem("desk");
      location.reload();
      throw Error("Sign in again.");
    } finally {
      refreshing = null;
    }
    return api(path, body, method, false);
  }
  const data = await response
    .json()
    .catch(() => ({ detail: "Server unavailable. Please try again." }));
  if (!response.ok)
    throw Error(
      data.detail || Object.values(data).flat().join(" ") || "Request failed",
    );
  return data;
}
