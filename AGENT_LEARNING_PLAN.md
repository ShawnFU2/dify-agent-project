# Dify Agent 后续学习路线

## 当前已完成

1. Dify 基础部署和初始化。
2. 模型接入和基础对话。
3. RAG 知识库问答。
4. Chatflow 多分支：
   - knowledge
   - plan
   - summary
   - note
5. 日志追踪和节点调试。
6. Dify API 调用。
7. 本地网页接入 Dify API。
8. 本地保存笔记工具服务。

## 当前阶段

阶段 1：Tool Calling / 工具调用。

已落地的本地能力：

```text
浏览器 -> 本地 Python 后端 -> 保存工具服务 -> G:\AgentLab\notes
```

已实现接口：

```text
POST http://127.0.0.1:8790/tools/save-note
```

请求体：

```json
{
  "title": "Python 入门",
  "content": "# Python 入门\n\n..."
}
```

返回：

```json
{
  "ok": true,
  "path": "G:\\AgentLab\\notes\\Python-入门.md"
}
```

## 重要边界

Dify Cloud 运行在云端，不能直接访问你电脑上的：

```text
http://127.0.0.1:8790
```

如果要让 Dify 的 HTTP 请求节点直接调用本地工具，需要二选一：

1. 使用公网隧道，把本地工具服务暴露成临时公网地址。
2. 使用本地自托管 Dify，让 Dify 和工具服务都运行在同一台电脑上。

当前为了学习工程原理，先采用本地网页代理调用保存工具。

## 后续总计划

### 阶段 2：多轮会话与状态

目标：

```text
理解 conversation_id、user、记忆窗口和多轮上下文。
```

验收：

```text
第一轮：我想学习 Python
第二轮：把刚才内容整理成 Markdown
第三轮：保存成笔记
```

### 阶段 3：网页前端增强

目标：

```text
把本地网页从测试页变成可用工具页。
```

已实现基础版：

```text
对话历史
快捷按钮
loading 状态
错误详情
复制回答
保存回答
```

### 阶段 4：安全与工程边界

目标：

```text
理解 API Key、后端代理、工具权限边界。
```

重点：

```text
API Key 不进前端
保存工具只写 G:\AgentLab\notes
文件名做白名单清洗
错误信息不泄露密钥
```

### 阶段 5：部署与稳定运行

目标：

```text
减少手动启动成本。
```

已新增：

```text
start-agent-lab.ps1
status-agent-lab.ps1
stop-agent-lab.ps1
```

使用方式：

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\start-agent-lab.ps1 -SkipDify
.\status-agent-lab.ps1
.\stop-agent-lab.ps1
```

### 阶段 6：Dify 架构与源码重点理解

学习顺序：

```text
docker compose
api
worker
plugin_daemon
weaviate
postgres
```

### 阶段 7：最终项目整理

最终产物：

```text
Dify Chatflow Agent
本地网页客户端
本地工具服务
学习笔记
项目 README
```
