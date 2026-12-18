# 部署与调度说明

## 1. 安装与登录

```bash
npm install -g @openai/codex   # 或项目内安装
codex login                    # 用自己的 ChatGPT 账号登录
```

登录态保存在 `~/.codex/auth.json`，是凭证：不入库、不外传、
不交给任何代充/代付服务。

## 2. 隔离工作区

```bash
mkdir -p ~/workspace/codex-remote/{projects,notes,templates}
cp AGENTS.md ~/workspace/codex-remote/
cp config/config.toml.example ~/.codex/config.toml   # 改 writable_roots 路径
```

`writable_roots` 只给 `codex-remote/`，Codex 改不了工作区之外的文件。

## 3. 派活（Muse 调度 Codex）

```bash
cd ~/workspace/codex-remote
codex exec --skip-git-repo-check "任务描述…" < /dev/null
```

注意：`codex exec` 要关 stdin，否则会等输入。派活时写明：
目标目录/文件、预期产出、自测命令与通过标准、禁区
（不碰凭证文件、不装依赖、不 git push）。一次一个目标。

验收：调度方亲自跑验收命令、核对实际 diff 和数字，
不信执行方自报；每次报告 token 用量。

## 4. 可选：第三方 Responses API provider

有些中转/公益站只提供 Responses API（`wire_api = "responses"`，
且要求流式）。接法：

1. 复制 `config/provider-profile.toml.example` 到
   `~/.codex/<name>.config.toml`，改模型名和 provider 名。
2. 启动本地代理注入 key（key 只进环境变量，不进配置）：

   ```bash
   PROVIDER_API_KEY=... PROVIDER_UPSTREAM=https://provider.example \
       proxy/start-proxy.sh
   ```

   代理还会补浏览器 User-Agent——部分网关对无 UA 请求返回 403。
3. 使用：`codex -p <name> exec "…"`；不加 `-p` 就是默认账号，
   两条额度池互不影响。

注意：第三方站可能停服、限流或换后端模型。只跑非敏感任务，
产出必须验收；模型名回显不证明后端身份。

## 5. 遥控（可选）

Codex 自带 remote control，可从手机/平板连云端会话。
手动启停即可，不建议加自动恢复守护。
