# Copyright 2026 ICE (curtis). Apache-2.0.
"""Minimal Streamable-HTTP MCP client for the PLE task containers.

The task's MCP servers (documents, spreadsheets, email, CAD) are reachable only
through the evaluator's `http` request, so every call here goes out as one
JSON-RPC POST to the server's URL. The full catalogue can hold hundreds of
tools (about 500 KB), which is too large to hand to a model as function
definitions. Instead the harness exposes two meta-tools:

  mcp_list(query, server)  search the catalogue, returning name, server and
                            parameter schema for the matches
  mcp_call(server, tool, arguments)  call one tool and return its text

That keeps the tool schema constant and lets any model discover the catalogue
in one cheap call.
"""

import json

import taskbridge

MAX_RESULT_CHARS = 20_000
MAX_CATALOGUE = 400  # tools kept per server; larger catalogues are truncated
LIST_TIMEOUT = 180


def _text_of(result):
  """Extracts text from a JSON-RPC result's content blocks."""
  parts = []
  for block in (result or {}).get("content") or []:
    if isinstance(block, dict):
      if block.get("type") == "text":
        parts.append(block.get("text") or "")
      elif block.get("type") == "resource":
        parts.append(json.dumps(block.get("resource"))[:4000])
  if not parts and result:
    parts.append(json.dumps(result)[:4000])
  return "\n".join(parts)


class MCP:
  """Connects to the task's MCP servers and calls their tools."""

  def __init__(self, session):
    self.session = session
    self.servers = {}  # name -> {"url","sid","version","tools":[...]}
    self.error = ""

  # ---- JSON-RPC plumbing -------------------------------------------------
  async def _post(self, server, payload, timeout_sec=LIST_TIMEOUT):
    """Posts one JSON-RPC message to `server` and returns the parsed result."""
    info = self.servers[server]
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
    }
    if info.get("sid"):
      headers["Mcp-Session-Id"] = info["sid"]
    if info.get("version"):
      headers["MCP-Protocol-Version"] = info["version"]
    reply = await self.session.http(
        info["url"],
        method="POST",
        headers=headers,
        body=json.dumps(payload).encode(),
        timeout_sec=timeout_sec,
    )
    lowered = {k.lower(): v for k, v in (reply.get("headers") or {}).items()}
    if lowered.get("mcp-session-id"):
      info["sid"] = lowered["mcp-session-id"]
    body = reply.get("body") or b""
    if not body.strip():
      return None
    text = body.decode("utf-8", "replace")
    if text.lstrip().startswith("{"):
      return json.loads(text)
    # SSE: collect the data: lines of the last event
    data = []
    for line in text.splitlines():
      if line.startswith("data:"):
        data.append(line[5:].strip())
    if not data:
      return None
    return json.loads("\n".join(data))

  async def _rpc(self, server, method, params=None, timeout_sec=LIST_TIMEOUT):
    """Sends a request and returns its result, raising on a JSON-RPC error."""
    payload = {"jsonrpc": "2.0", "id": "%s-%d" % (method, len(self.servers)),
               "method": method}
    if params is not None:
      payload["params"] = params
    reply = await self._post(server, payload, timeout_sec)
    if not isinstance(reply, dict):
      return {}
    if reply.get("error"):
      raise taskbridge.TaskError(
          "MCP %s: %s" % (method, str(reply["error"])[:300])
      )
    return reply.get("result") or {}

  # ---- lifecycle --------------------------------------------------------
  async def connect(self):
    """Initialises every server and pulls its tool catalogue."""
    for entry in self.session.mcp_servers or []:
      name, url = entry.get("name"), entry.get("url")
      if not name or not url:
        continue
      self.servers[name] = {"url": url, "sid": None, "version": None,
                            "tools": []}
      try:
        init = await self._rpc(
            name,
            "initialize",
            {
                "protocolVersion": "2025-06-18",
                "capabilities": {},
                "clientInfo": {"name": "ice-gates", "version": "1"},
            },
        )
        self.servers[name]["version"] = init.get("protocolVersion")
        await self._post(name, {"jsonrpc": "2.0",
                                "method": "notifications/initialized"})
        cursor, tools = None, []
        for _ in range(20):
          params = {"cursor": cursor} if cursor else {}
          listed = await self._rpc(name, "tools/list", params)
          tools.extend(listed.get("tools") or [])
          cursor = listed.get("nextCursor")
          if not cursor or len(tools) >= MAX_CATALOGUE:
            break
        self.servers[name]["tools"] = tools[:MAX_CATALOGUE]
        await self.session.log(
            "mcp %s: %d tools" % (name, len(self.servers[name]["tools"]))
        )
      except Exception as exc:  # a broken server must not sink the task
        self.error = "%s: %s" % (name, str(exc)[:200])
        await self.session.log("mcp %s failed: %s" % (name, str(exc)[:200]))

  # ---- what the model sees ---------------------------------------------
  def catalogue_text(self, limit_per_server=12):
    """Short description of the servers for the prompt."""
    if not self.servers:
      return "(no MCP servers for this task)"
    lines = []
    for name, info in self.servers.items():
      names = [t.get("name", "") for t in info["tools"][:limit_per_server]]
      lines.append(
          "- %s: %d tools, e.g. %s" % (name, len(info["tools"]), ", ".join(names))
      )
    lines.append(
        "Use mcp_list to search a catalogue (query matches name and"
        " description) and mcp_call to run one tool."
    )
    return "\n".join(lines)

  def tool_specs(self):
    """OpenAI tool definitions for the two meta-tools."""
    if not self.servers:
      return []
    servers = sorted(self.servers)
    return [
        {
            "type": "function",
            "function": {
                "name": "mcp_list",
                "description": (
                    "Search the task's MCP tool catalogues. Returns each match's"
                    " server, tool name, description and parameter schema."
                ),
                "parameters": {
                    "type": "object",
                    "properties": {
                        "query": {"type": "string"},
                        "server": {"type": "string", "enum": servers},
                    },
                    "required": ["query"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "mcp_call",
                "description": (
                    "Call one MCP tool with a JSON object of arguments and"
                    " return its text output."
                ),
                "parameters": {
                    "type": "object",
                    "properties": {
                        "server": {"type": "string", "enum": servers},
                        "tool": {"type": "string"},
                        "arguments": {"type": "object"},
                    },
                    "required": ["server", "tool"],
                },
            },
        },
    ]

  # ---- tool implementations --------------------------------------------
  async def search(self, query, server=None):
    """Returns a compact JSON list of matching tools."""
    q = (query or "").lower()
    hits = []
    for name, info in self.servers.items():
      if server and name != server:
        continue
      for tool in info["tools"]:
        hay = (tool.get("name", "") + " " + (tool.get("description") or "")).lower()
        if not q or all(word in hay for word in q.split()):
          hits.append({
              "server": name,
              "tool": tool.get("name"),
              "description": (tool.get("description") or "")[:300],
              "parameters": tool.get("inputSchema"),
          })
        if len(hits) >= 25:
          break
    if not hits:
      return "no tool matched %r" % query
    return json.dumps(hits, ensure_ascii=False)[:MAX_RESULT_CHARS]

  async def call(self, server, tool, arguments):
    """Calls one tool and returns its text output."""
    if server not in self.servers:
      return "error: no MCP server named %r (have %s)" % (
          server, ", ".join(self.servers))
    result = await self._rpc(
        server,
        "tools/call",
        {"name": tool, "arguments": arguments or {}},
        timeout_sec=300,
    )
    if result.get("isError"):
      return "tool error: " + _text_of(result)[:2000]
    text = _text_of(result)
    if len(text) > MAX_RESULT_CHARS:
      text = text[:MAX_RESULT_CHARS] + "\n[... truncated]"
    return text or "(the tool returned no text)"
