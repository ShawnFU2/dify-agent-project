# Agent Learning Lab

这是一个从 0 开始学习 Agent 工程的本地实验项目。

项目目标不是做一个复杂产品，而是完整跑通一条 Agent 应用链路：

```text
用户输入 -> 本地网页 -> 本地后端 -> Dify Agent -> 工具服务 -> 本地文件
```

## 项目目标

本项目用于理解：

1. Dify Chatflow 如何组织 Agent 能力。
2. RAG 知识库如何根据资料回答问题。
3. 意图判断和条件分支如何让不同问题走不同流程。
4. API 如何把 Agent 接入网页。
5. 为什么 API Key 必须放在后端。
6. 本地工具服务如何让 Agent 具备“保存文件”等外部能力。

## 当前能力

当前 Agent 支持四类任务：

| 能力 | 说明 |
|---|---|
| 知识库问答 | 根据上传资料回答，例如“我的目标分为哪三个阶段？” |
| 学习计划生成 | 根据用户目标生成学习计划 |
| 文本总结 | 总结用户输入的一段文字 |
| Markdown 笔记 | 生成 Markdown 学习笔记，并可保存到本地 |

## 系统架构

```text
浏览器
  |
  v
本地网页 http://127.0.0.1:8787
  |
  v
Python 后端 server.py
  |
  +--> Dify API https://api.dify.ai/v1/chat-messages
  |
  +--> 保存工具 http://127.0.0.1:8790/tools/save-note
            |
            v
        G:\AgentLab\notes
```

## Dify Chatflow 流程

当前 Dify Chatflow 的核心结构：

```text
用户输入
  -> 意图判断
  -> 条件分支
       -> knowledge: 知识检索 -> 知识库回答
       -> plan: 学习计划生成
       -> summary: 文本总结
       -> note: Markdown 笔记生成
  -> 直接回复
```

意图分类结果包括：

```text
knowledge
plan
summary
note
```

## RAG 工作原理

RAG 的基本链路：

```text
用户问题
  -> 知识库检索
  -> 返回相关 chunk
  -> 把 chunk 放进 LLM 上下文
  -> LLM 根据资料回答
```

关键点：

1. 知识库不是让模型“记住文件”，而是查询时把相关片段找出来。
2. 如果检索不到相关内容，Agent 应回答“资料中没有提到”。
3. `top_k` 控制最多召回多少段内容，但不是越大越好。

## API 调用方式

本地网页不会直接请求 Dify。

正确链路：

```text
前端 JS -> 本地 Python 后端 -> Dify API
```

原因：

```text
API Key 不能出现在浏览器 JS、Network 请求或页面源码里。
```

## 工具调用方式

当前本地工具是保存 Markdown 笔记。

接口：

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

安全限制：

1. 只能写入 `G:\AgentLab\notes`。
2. 文件名会被清洗。
3. 自动追加 `.md`。
4. 重名文件自动追加时间戳。

## 本地运行步骤

进入项目目录：

```powershell
cd C:\Users\LENOVO\Documents\Agent学习
```

临时允许当前 PowerShell 窗口运行脚本：

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

设置 Dify API Key：

```powershell
$env:DIFY_API_KEY="app-你的-key"
```

启动本地服务：

```powershell
.\start-agent-lab.ps1 -SkipDify
```

打开网页：

```text
http://127.0.0.1:8787
```

查看状态：

```powershell
.\status-agent-lab.ps1
```

停止服务：

```powershell
.\stop-agent-lab.ps1
```

## 常见问题

### 1. PowerShell 禁止运行脚本

执行：

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

这只影响当前 PowerShell 窗口。

### 2. 网页能回答，但不能保存文件

检查保存工具是否运行：

```powershell
.\status-agent-lab.ps1
```

预期：

```text
Port 8790: running
Save tool health: True
```

### 3. Dify Cloud 不能直接访问 127.0.0.1

Dify Cloud 在云端，`127.0.0.1` 指的是 Dify 云服务器自己，不是你的电脑。

如果要让 Dify Cloud 的 HTTP 请求节点调用本地工具，需要：

1. 使用公网隧道。
2. 或者使用本地自托管 Dify。

当前项目使用本地网页后端代理调用工具，适合学习工程原理。

### 4. 回答里出现 `<think>`

前端会清理 `<think>...</think>`，但更好的做法是在模型和提示词层面减少推理过程输出。

## 下一步扩展

可选扩展方向：

1. 把保存工具接入公网隧道，让 Dify Cloud 直接调用。
2. 增加上传文件能力。
3. 增加笔记列表和预览页面。
4. 增加 SQLite 保存对话历史。
5. 把本地网页部署成局域网可访问的小应用。
6. 回到 Dify 自托管版本，观察 `api`、`worker`、`weaviate`、`postgres` 的实际协作。

## 项目结构

```text
Agent学习
├── README.md
├── AGENT_LEARNING_PLAN.md
├── FINAL_CHECKLIST.md
├── start-agent-lab.ps1
├── status-agent-lab.ps1
├── stop-agent-lab.ps1
└── dify_web_client
    ├── server.py
    ├── tool_service.py
    ├── README.md
    └── public
        ├── index.html
        ├── app.js
        └── styles.css
```
