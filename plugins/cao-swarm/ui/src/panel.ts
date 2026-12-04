import { App, applyDocumentTheme, applyHostStyleVariables } from "@modelcontextprotocol/ext-apps";

type Terminal = { id: string; agent_profile?: string; provider?: string; status?: string };
type Session = { id: string; label?: string; terminals: Terminal[] | null };
type Status = {
  ok: boolean; running: boolean; message: string; url?: string;
  version?: string; backend?: string; warnings?: string[];
  profiles?: { name: string; role?: string }[] | null; sessions?: Session[] | null;
};
type Reply = { ok: boolean; message: string; output?: string; state?: string; task_state?: string };

const app = new App({ name: "ControlMesh CAO Swarm", version: "0.1.0" }, {});
const element = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;
const form = element<HTMLFormElement>("team");
const profiles = element<HTMLSelectElement>("profiles");
const add = element<HTMLButtonElement>("add");
const launch = element<HTMLButtonElement>("launch");
const refresh = element<HTMLButtonElement>("refresh");
const openWeb = element<HTMLButtonElement>("open-web");
const sessions = element("sessions");
const members: string[] = [];
let current: Status | undefined;
let launching = false;

function escapeHtml(value: unknown) {
  return String(value ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;")
    .replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}

function feedback(message: string, error = false) {
  const node = element("feedback");
  node.textContent = message;
  node.dataset.error = String(error);
}

async function call<T>(name: string, args: Record<string, unknown> = {}, timeout = 20_000) {
  const response = await app.callServerTool({ name, arguments: args }, { timeout });
  if (response.isError || !response.structuredContent) {
    const message = response.content.find((item) => item.type === "text");
    throw new Error(message?.text || "MCP 工具没有返回结果");
  }
  return response.structuredContent as T;
}

function renderMembers() {
  const available = new Set(current?.profiles?.map((profile) => profile.name));
  for (const option of profiles.options) option.disabled = option.value !== "" && !available.has(option.value);
  profiles.disabled = !available.size || launching;
  add.disabled = profiles.disabled || !profiles.value || members.length >= 8;
  launch.disabled = launching || !members.length || members.some((name) => !available.has(name));
  element("members").innerHTML = members.map((name, index) =>
    `<li>${escapeHtml(name)} <button type="button" aria-label="移除 ${escapeHtml(name)}" data-index="${index}" ${launching ? "disabled" : ""}>移除</button></li>`).join("");
}

function renderTerminal(terminal: Terminal) {
  const id = escapeHtml(terminal.id);
  return `<div class="terminal">
    <div class="row spread"><strong>${escapeHtml(terminal.agent_profile || terminal.id)}</strong>
      <span>${escapeHtml([terminal.provider, terminal.status].filter(Boolean).join(" · "))}</span></div>
    <div class="row"><button data-action="read" data-id="${id}">读输出</button>
      <label class="send"><input aria-label="给 ${id} 发指令" placeholder="向此成员发送指令"></label>
      <button data-action="send" data-id="${id}">发送</button>
      <button class="danger" data-action="close-terminal" data-id="${id}">关闭</button></div>
    <pre hidden></pre>
  </div>`;
}

function renderStatus(data: Status) {
  current = data;
  const choice = profiles.value;
  profiles.replaceChildren(new Option("选择成员", ""));
  for (const profile of data.profiles ?? []) {
    const label = [profile.name, profile.role].filter(Boolean).join(" · ");
    profiles.add(new Option(label, profile.name));
  }
  if (data.profiles?.some((profile) => profile.name === choice)) profiles.value = choice;
  renderMembers();
  element("health").textContent = data.running
    ? [data.version && "CAO " + data.version, data.backend, data.url].filter(Boolean).join(" · ")
    : data.message;
  openWeb.hidden = !data.running || !app.getHostCapabilities()?.openLinks;
  if (data.warnings?.length) feedback(data.warnings.join("；"), true);
  sessions.innerHTML = data.sessions?.map((session) => `<article class="session">
    <div class="row spread"><h3>${escapeHtml(session.label || session.id)}</h3>
      <button class="danger" data-action="close-session" data-id="${escapeHtml(session.id)}">关闭</button></div>
    ${session.terminals?.map(renderTerminal).join("") ||
      (session.terminals ? "暂无终端" : "终端状态不可用")}
  </article>`).join("")
    || (data.sessions ? "暂无会话" : "会话不可用");
}

async function readStatus(showErrors = true) {
  refresh.disabled = true;
  try {
    renderStatus(await call<Status>("cao_status"));
  } catch (error) {
    if (showErrors) feedback(String(error), true);
  } finally {
    refresh.disabled = false;
  }
}

profiles.onchange = renderMembers;
add.onclick = () => {
  members.push(profiles.value);
  renderMembers();
};
element("members").onclick = (event) => {
  const button = (event.target as HTMLElement).closest<HTMLButtonElement>("button[data-index]");
  if (!button) return;
  members.splice(Number(button.dataset.index), 1);
  renderMembers();
};
refresh.onclick = () => void readStatus();
openWeb.onclick = () => {
  if (current?.url) void app.openLink({ url: current.url }).catch((error) => feedback(String(error), true));
};

form.onsubmit = async (event) => {
  event.preventDefault();
  if (launch.disabled) return;
  launching = true;
  renderMembers();
  feedback("正在创建协作组");
  const fields = new FormData(form);
  try {
    const response = await call<Reply>("cao_launch_team", {
      session_name: String(fields.get("session")).trim(),
      working_directory: String(fields.get("directory")).trim(),
      initial_task: String(fields.get("task")),
      profiles: [...members],
      use_worktree: fields.has("worktree"),
    }, 2_500_000);
    await readStatus(false);
    feedback([response.message, response.task_state === "sent" ? "初始任务已发送" : ""]
      .filter(Boolean).join("。"), !response.ok);
  } catch (error) {
    await readStatus(false);
    feedback("创建结果待确认。先查看会话列表。 " + String(error), true);
  } finally {
    launching = false;
    renderMembers();
  }
};

sessions.onclick = async (event) => {
  const button = (event.target as HTMLElement).closest<HTMLButtonElement>("button[data-action]");
  if (!button) return;
  const { action, id } = button.dataset;
  const node = button.closest<HTMLElement>(".terminal");
  const draft = node?.querySelector<HTMLInputElement>("input");
  if (action === "send" && !draft?.value.trim()) return;
  if (action?.startsWith("close") && !button.dataset.confirm) {
    button.dataset.confirm = "true";
    button.textContent = action === "close-session" ? "确认关闭会话" : "确认关闭终端";
    return;
  }
  button.disabled = true;
  try {
    if (action === "read") {
      const output = node?.querySelector("pre");
      const data = await call<Reply>("cao_terminal_output", { terminal_id: id });
      if (output) {
        output.hidden = false;
        output.textContent = data.ok ? data.output || "暂无输出" : data.message;
      }
    } else if (action === "send" && draft) {
      const data = await call<Reply>("cao_send_input", { terminal_id: id, message: draft.value }, 40_000);
      if (data.ok) draft.value = "";
      feedback(data.message, !data.ok);
    } else {
      const kind = action === "close-session" ? "session" : "terminal";
      const data = await call<Reply>("cao_close_target", { kind, target_id: id }, 70_000);
      await readStatus(false);
      feedback(data.message, !data.ok);
    }
  } catch (error) {
    feedback(String(error), true);
  } finally {
    button.disabled = false;
    if (button.dataset.confirm) {
      delete button.dataset.confirm;
      button.textContent = "关闭";
    }
  }
};

app.ontoolresult = (result) => {
  if (typeof result.structuredContent?.running === "boolean") {
    renderStatus(result.structuredContent as Status);
  }
};
app.onhostcontextchanged = (context) => {
  if (context.theme) applyDocumentTheme(context.theme);
  if (context.styles?.variables) applyHostStyleVariables(context.styles.variables);
};
app.connect().then(() => {
  const context = app.getHostContext();
  if (context?.theme) applyDocumentTheme(context.theme);
  if (context?.styles?.variables) applyHostStyleVariables(context.styles.variables);
  return readStatus();
}).catch((error) => feedback(String(error), true));
