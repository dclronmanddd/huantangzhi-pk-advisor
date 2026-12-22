#!/usr/bin/env python3
"""幻唐志 PK 顾问 - 本地盯屏工具（原型）
功能：定时截取幻唐志窗口 -> 发给云端视觉模型分析 -> 建议显示在终端/通知
依赖：macOS 自带 screencapture；Python3 标准库（无需 pip 安装）
配置：同目录 config.json 填 api_key / model / interval_seconds
"""
import base64, json, os, subprocess, sys, time, urllib.request, hashlib

BASE = os.path.dirname(os.path.abspath(__file__))
CFG_PATH = os.path.join(BASE, "config.json")
SHOT = os.path.join(BASE, "shot.jpg")

PROMPT_TEMPLATE = """你是幻唐志（多益回合制网游）PK顾问。玩家队伍配置如下：
{team_profile}
先判断画面类型：
- 日常/任务/挂机画面（无敌方单位、无回合倒计时）：只回复"日常画面"加一句当前在做什么
- PK/战斗画面（有敌方单位、回合数、操作倒计时）：简短输出
  1. 战况：双方人数、敌方门派（能认出多少写多少）、血量状态
  2. 敌方血量推算：结合血条比例估算
  3. 敌方下一步最可能的动作（封印优先封谁、输出集火谁）
  4. 本回合每个账号各自操作建议（人物+宝宝）+ 一个备选
不要编造看不清的数字，不确定的标注"看不清"。"""


def load_cfg():
    if not os.path.exists(CFG_PATH):
        print("缺少 config.json，请复制 config.example.json 并填入 API key")
        sys.exit(1)
    with open(CFG_PATH) as f:
        return json.load(f)


def find_window_id():
    """用 AppleScript 找幻唐志窗口 ID"""
    script = '''
    tell application "System Events"
        repeat with p in (every process whose visible is true)
            repeat with w in (every window of p)
                if name of w contains "幻唐志" then return id of w
            end repeat
        end repeat
    end tell
    return ""
    '''
    out = subprocess.run(["osascript", "-e", script], capture_output=True, text=True)
    return out.stdout.strip()


def capture(window_id):
    if window_id:
        r = subprocess.run(["screencapture", "-x", "-l", window_id, "-t", "jpg", SHOT],
                           capture_output=True)
        if r.returncode == 0 and os.path.exists(SHOT):
            return True
    # 兜底：全屏截图
    r = subprocess.run(["screencapture", "-x", "-t", "jpg", SHOT], capture_output=True)
    return r.returncode == 0


def analyze(cfg):
    with open(SHOT, "rb") as f:
        b64 = base64.b64encode(f.read()).decode()
    body = {
        "model": cfg.get("model", "gemini-3.5-flash-lite"),
        "messages": [{
            "role": "user",
            "content": [
                {"type": "text", "text": PROMPT_TEMPLATE.format(team_profile=cfg.get("team_profile", "（未配置，在 config.json 的 team_profile 里填写你的账号、门派、速度与技能）"))},
                {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}},
            ],
        }],
        "max_tokens": 600,
    }
    req = urllib.request.Request(
        cfg.get("base_url", "https://generativelanguage.googleapis.com/v1beta/openai") + "/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json",
                 "Authorization": f"Bearer {cfg['api_key']}"},
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.load(resp)
    return data["choices"][0]["message"]["content"]


def notify(text):
    first = text.strip().splitlines()[0][:80] if text.strip() else ""
    subprocess.run(["osascript", "-e",
                    f'display notification "{first}" with title "幻唐志PK顾问"'],
                   capture_output=True)


def main():
    cfg = load_cfg()
    interval = cfg.get("interval_seconds", 8)
    print(f"顾问启动：每 {interval} 秒抓一帧，Ctrl+C 停止")
    last_hash = None
    while True:
        try:
            wid = find_window_id()
            if capture(wid):
                with open(SHOT, "rb") as f:
                    h = hashlib.md5(f.read()).hexdigest()
                if h != last_hash:  # 画面没变就不重复分析，省钱省电
                    last_hash = h
                    t0 = time.time()
                    result = analyze(cfg)
                    print(f"\n[{time.strftime('%H:%M:%S')}] 分析耗时 {time.time()-t0:.1f}s")
                    print(result)
                    if "非战斗" not in result:
                        notify(result)
            time.sleep(interval)
        except KeyboardInterrupt:
            print("\n已停止")
            break
        except Exception as e:
            print(f"出错：{e}，{interval} 秒后重试")
            time.sleep(interval)


if __name__ == "__main__":
    main()
