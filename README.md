# Web3 Job Monitor

自動監控 Web3 Freelance 平台，找到符合技能的案件後通知你。

## 監控平台

- LaborX
- Dework  
- Gitcoin Bounties

## 篩選關鍵字

Python, Bot, Trading, API, Crypto, Telegram, Discord, Automation, Web3, Blockchain

## 設置 (GitHub Actions)

1. Fork 這個 repo
2. 去 Settings → Secrets and variables → Actions
3. 新增兩個 Repository secrets:
   - `TG_BOT_TOKEN`: 你的 Telegram Bot Token
   - `TG_CHAT_ID`: 你的 Telegram Chat ID

## 手動運行

```bash
pip install requests beautifulsoup4
export TG_BOT_TOKEN="your_token"
export TG_CHAT_ID="your_chat_id"
python monitor.py
```

## 排程

GitHub Actions 每 30 分鐘自動執行一次。
