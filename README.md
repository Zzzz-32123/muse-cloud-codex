# Muse 云端 Codex

在 Muse 的云端电脑上部署 OpenAI Codex，并由 Muse 调度它干活的配置与脚本合集。

## 架构

```
手机/平板 ──遥控──> Muse（主 agent）
                        │ 派活 / 验收 / 汇报 token 用量
                        ▼
                   Codex（云端，隔离工作区 codex-remote/）
                        │
                        ├─ 默认 provider：ChatGPT 登录（自己的账号）
                        └─ 可选 provider：第三方 Responses API（本地代理注入 key）
```

## 核心设计

1. **隔离**：Codex 的 sandbox 只允许写 `codex-remote/` 一个目录
   （`sandbox_mode = "workspace-write"` + `writable_roots` 锁定），
   碰不到 Muse 的记忆、配置和其他项目文件。Muse 也不动
   `codex-remote/`，除非主人明确要求。
2. **调度**：Muse 用 `codex exec` 非交互派活，一次一个目标，
   写明目标目录、预期产出、自测命令和禁区；产出由 Muse
   按验收清单逐项核对（文件数、图数、测试结果），不信自报。
3. **用量汇报**：每次派活报告 token 用量，和其他模型 API 一样记账。
4. **可选第三方 provider**：通过本地代理把 API key 注入请求，
   key 不落盘到 Codex 配置；profile 与默认登录共存，
   `codex -p <profile>` 切换，不加参数就是原账号。

## 目录

- `config/` — Codex 配置模板（主配置 + 第三方 provider profile）
- `templates/` — 派活任务模板与验收清单
- `proxy/` — 本地代理（注入 key + User-Agent，SSE 透传）
- `docs/` — 部署与调度说明
- `AGENTS.md` — Codex 隔离工作区的规矩模板

## 安全说明

- 仓库不含任何登录态、token、API key、账号信息。
- ChatGPT 登录在云端电脑上由主人本人完成，`auth.json` 永不入库。
- 第三方 API 的 key 只通过环境变量/保险库注入代理进程，
  不要写进配置文件或聊天记录。
- 第三方公益/中转 API 可能随时停服或限流，只用于非敏感任务，
  产出必须验收；不要把敏感代码和数据发过去。

## 快速开始

见 `docs/setup.md`。
