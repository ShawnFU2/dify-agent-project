# Dify Web Client

本目录是一个最小本地网页客户端：

- 前端只请求本地 Python 后端。
- Dify API Key 只放在后端环境变量里。
- 保存笔记通过本地工具服务写入 `G:\AgentLab\notes`。

## 启动

在 PowerShell 中进入项目根目录后执行：

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
$env:DIFY_API_KEY="app-你的-key"
.\start-agent-lab.ps1 -SkipDify
```

然后打开：

```text
http://127.0.0.1:8787
```

查看本地服务状态：

```powershell
.\status-agent-lab.ps1
```

停止本地服务：

```powershell
.\stop-agent-lab.ps1
```

## 单独启动

保存工具服务：

```powershell
python .\tool_service.py
```

网页后端：

```powershell
python .\server.py
```

## 关键原理

浏览器不能直接持有 Dify API Key，所以请求链路是：

```text
浏览器 -> 本地 Python 后端 -> Dify API
```

保存笔记的链路是：

```text
浏览器 -> 本地 Python 后端 -> 保存工具服务 -> G:\AgentLab\notes
```

Dify Cloud 不能直接访问你电脑上的 `127.0.0.1:8790`。如果要让 Dify 的 HTTP 请求节点直接调用本地工具，需要使用公网隧道，或者改回本地自托管 Dify。
