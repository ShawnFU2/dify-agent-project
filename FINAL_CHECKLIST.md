# Final Checklist

用这份清单确认项目是否完整。

## 1. Dify Chatflow

- [ ] 已发布 Chatflow。
- [ ] 意图判断节点能输出 `knowledge`、`plan`、`summary`、`note`。
- [ ] 条件分支能正确路由四类问题。
- [ ] 知识库问答能引用上传资料。
- [ ] 资料外问题能回答“资料中没有提到”。

## 2. 本地网页

- [ ] 能打开 `http://127.0.0.1:8787`。
- [ ] 能输入问题并收到 Dify 回答。
- [ ] 快捷按钮可用。
- [ ] 能显示对话历史。
- [ ] 能复制回答。
- [ ] 能保存回答为 Markdown。

## 3. 本地工具服务

- [ ] `http://127.0.0.1:8790/health` 返回正常。
- [ ] `POST /tools/save-note` 能保存文件。
- [ ] 文件保存到 `G:\AgentLab\notes`。
- [ ] 非法路径不会逃出 `G:\AgentLab\notes`。

## 4. 安全边界

- [ ] 前端代码中没有 Dify API Key。
- [ ] API Key 只通过 PowerShell 环境变量传给后端。
- [ ] 错误信息不显示 API Key。
- [ ] 保存工具不允许指定任意绝对路径。

## 5. 启动与停止

- [ ] `start-agent-lab.ps1` 能启动服务。
- [ ] `status-agent-lab.ps1` 能查看服务状态。
- [ ] `stop-agent-lab.ps1` 能停止服务。
- [ ] 重复运行启动脚本不会重复启动多个服务。

## 6. 四类验收问题

知识库问答：

```text
我的目标分为哪三个阶段？
```

学习计划：

```text
我想学习 Python，每天 30 分钟，应该怎么开始？
```

文本总结：

```text
请帮我总结这段文字：今天我们完成了 Dify Chatflow 的四个能力：知识库问答、学习计划生成、文本总结和 Markdown 笔记生成。
```

Markdown 笔记：

```text
请帮我生成一份 Python 入门 Markdown 学习笔记，并保存
```

## 7. 最终交付物

- [ ] Dify Chatflow Agent。
- [ ] 本地网页客户端。
- [ ] 本地保存工具服务。
- [ ] `G:\AgentLab\notes` 学习笔记。
- [ ] 项目 README。
- [ ] 最终验收清单。
