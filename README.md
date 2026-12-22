# 幻唐志 PK 顾问（Huantangzhi PK Advisor）

一个运行在 macOS 本地的回合制网游《幻唐志》PK 实时顾问工具：定时截取游戏窗口画面，画面发生变化时调用云端视觉大模型分析战况，给出本回合的操作建议。所有操作仍由玩家手动完成，本工具只提供建议，不模拟任何键鼠输入。

## 功能

- 每 8 秒（可配置）截取游戏窗口，画面无变化时跳过分析，节省 API 费用
- 自动区分日常/任务画面与 PK 战斗画面：日常只报一句，PK 才输出完整建议
- PK 建议包括：战况判断、敌方血量推算、敌方下一步动作预测、每个账号（人物+宝宝）的操作建议与备选方案
- 建议打印在终端并弹出 macOS 系统通知
- 队伍配置（账号、门派、速度、技能）写在本地 `config.json`，不随代码公开

## 快速开始

依赖：macOS、Python 3（仅标准库，无需 pip 安装）、一个 OpenAI 兼容的视觉模型 API（默认配置为 Google Gemini）。

```bash
git clone https://github.com/dclronmanddd/huantangzhi-pk-advisor.git
cd huantangzhi-pk-advisor
cp config.example.json config.json
# 编辑 config.json：填入 api_key，并在 team_profile 中填写你的队伍配置
python3 advisor.py
```

首次运行需在「系统设置 → 隐私与安全性 → 屏幕录制」中允许终端。

## 配置说明

`config.json` 字段：

| 字段 | 说明 |
| --- | --- |
| `api_key` | 视觉模型 API 密钥（仅保存在本地，已被 .gitignore 排除） |
| `base_url` | OpenAI 兼容接口地址 |
| `model` | 模型名，如 `gemini-3.5-flash-lite` |
| `interval_seconds` | 截屏间隔秒数 |
| `team_profile` | 你的队伍配置文本：账号角色、门派、气血/速度、关键技能与速度序 |

## 已知限制

- 原型阶段：建议显示在终端与系统通知，暂无游戏内悬浮窗
- 单次分析约 3–8 秒，取决于网络与模型
- 门派/技能知识依赖模型与提示词，建议结合自己的队伍配置迭代提示词

## 免责声明

本工具仅提供信息参考，不自动操作游戏。使用者应自行确认其使用方式符合游戏运营方的服务条款。

## License

MIT
