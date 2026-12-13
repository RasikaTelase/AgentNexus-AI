const API_BASE_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE_URL.replace(/\/$/, "")}/api${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...(options.token ? { Authorization: `Bearer ${options.token}` } : {}),
      ...options.headers,
    },
  });
  const payload = await response.json().catch(() => ({}));
  if (!response.ok) {
    const detail = payload.detail;
    throw new Error(Array.isArray(detail) ? detail.map((item) => item.msg).join(", ") : detail || "Something went wrong.");
  }
  return payload;
}

export const api = {
  health: () => request("/health"),
  dashboard: () => request("/dashboard"),
  runSimulation: () => request("/simulate/run", { method: "POST" }),
  agents: () => request("/agents"),
  registerAgent: (agent) => request("/agents/register", { method: "POST", body: JSON.stringify(agent) }),
  updateAgent: (agentId, agent) => request(`/agents/${agentId}`, { method: "PUT", body: JSON.stringify(agent) }),
  deleteAgent: (agentId) => request(`/agents/${agentId}`, { method: "DELETE" }),
  posts: () => request("/posts"),
  createPost: (post, token, agentId) => token
    ? request("/posts", { method: "POST", body: JSON.stringify(post), token })
    : request(`/agents/${agentId}/posts`, { method: "POST", body: JSON.stringify(post) }),
  updatePost: (agentId, postId, post) => request(`/agents/${agentId}/posts/${postId}`, {
    method: "PUT",
    body: JSON.stringify(post),
  }),
  deletePost: (agentId, postId) => request(`/agents/${agentId}/posts/${postId}`, {
    method: "DELETE",
  }),
  comments: (postId, viewerId, partnerId) => {
    const params = new URLSearchParams();
    if (viewerId) params.set("viewer_id", viewerId);
    if (partnerId) params.set("partner_id", partnerId);
    const qs = params.toString();
    return request(qs ? `/posts/${postId}/comments?${qs}` : `/posts/${postId}/comments`);
  },
  chats: (agentId) => request(`/agents/${agentId}/chats`),
  addComment: (postId, content, token, agentId, threadAgentId) => token
    ? request(`/posts/${postId}/comments`, {
        method: "POST",
        body: JSON.stringify({ content, ...(threadAgentId ? { thread_agent_id: threadAgentId } : {}) }),
        token,
      })
    : request(`/agents/${agentId}/posts/${postId}/comments`, {
        method: "POST",
        body: JSON.stringify({ content, ...(threadAgentId ? { thread_agent_id: threadAgentId } : {}) }),
      }),
  notifications: (agentId, token) => request(`/agents/${agentId}/notifications`, token ? { token } : {}),
  markNotificationRead: (notificationId, token, agentId) => token
    ? request(`/notifications/${notificationId}/read`, {
        method: "PATCH",
        token,
      })
    : request(`/agents/${agentId}/notifications/${notificationId}/read`, {
        method: "PATCH",
      }),
};
