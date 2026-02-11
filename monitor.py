#!/usr/bin/env python3
"""
Web3 Freelance 任務監控器 (GitHub Actions 版)
"""

import requests
import json
import os
import sys
import argparse
from datetime import datetime
from bs4 import BeautifulSoup

# ========== 配置 ==========

TG_BOT_TOKEN = os.getenv("TG_BOT_TOKEN", "")
TG_CHAT_ID = os.getenv("TG_CHAT_ID", "")

INCLUDE_KEYWORDS = [
    "python", "bot", "trading", "api", "automated", "backtest",
    "telegram", "discord", "scraping", "crypto", "binance", 
    "algorithmic", "quantitative", "automation", "script",
    "web3", "blockchain", "smart contract", "solidity"
]

EXCLUDE_KEYWORDS = [
    "react", "frontend", "ui/ux", "design", "figma", "wordpress",
    "content writer", "seo", "marketing manager", "social media manager"
]

# ========== 工具函數 ==========

def send_telegram(message):
    if not TG_BOT_TOKEN or not TG_CHAT_ID:
        print("[TG] Missing credentials")
        return False
    
    url = f"https://api.telegram.org/bot{TG_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TG_CHAT_ID,
        "text": message,
        "parse_mode": "HTML",
        "disable_web_page_preview": True
    }
    try:
        resp = requests.post(url, json=payload, timeout=10)
        return resp.status_code == 200
    except Exception as e:
        print(f"[TG Error] {e}")
        return False

def matches_keywords(text):
    text_lower = text.lower()
    for kw in EXCLUDE_KEYWORDS:
        if kw.lower() in text_lower:
            return False
    for kw in INCLUDE_KEYWORDS:
        if kw.lower() in text_lower:
            return True
    return False

def load_seen_jobs():
    try:
        with open("seen_jobs.json", "r") as f:
            return set(json.load(f))
    except:
        return set()

def save_seen_jobs(seen):
    with open("seen_jobs.json", "w") as f:
        json.dump(list(seen), f)

# ========== 平台爬蟲 ==========

def check_laborx(seen_jobs):
    """監控 LaborX"""
    jobs_found = []
    url = "https://laborx.com/gigs"
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
    
    try:
        resp = requests.get(url, headers=headers, timeout=15)
        soup = BeautifulSoup(resp.text, 'html.parser')
        
        # 找所有任務連結
        links = soup.find_all('a', href=True)
        for link in links:
            href = link.get('href', '')
            if '/gigs/' in href and href not in seen_jobs:
                title = link.get_text(strip=True)
                if title and matches_keywords(title):
                    jobs_found.append({
                        "platform": "LaborX",
                        "title": title[:100],
                        "url": f"https://laborx.com{href}" if not href.startswith('http') else href,
                        "budget": "Check link"
                    })
                seen_jobs.add(href)
        
        print(f"[LaborX] Checked, found {len(jobs_found)} matching jobs")
        
    except Exception as e:
        print(f"[LaborX Error] {e}")
    
    return jobs_found

def check_dework(seen_jobs):
    """監控 Dework"""
    jobs_found = []
    url = "https://api.dework.xyz/graphql"
    
    query = """
    query {
        tasks(filter: { statuses: [TODO] }, pagination: { limit: 50 }) {
            id
            name
            description
            permalink
        }
    }
    """
    
    try:
        resp = requests.post(
            url, 
            json={'query': query},
            headers={'Content-Type': 'application/json'},
            timeout=15
        )
        
        data = resp.json()
        tasks = data.get('data', {}).get('tasks', []) if data.get('data') else []
        
        for task in tasks:
            task_id = task.get('id')
            if not task_id or task_id in seen_jobs:
                continue
            
            name = task.get('name', '')
            description = task.get('description', '') or ''
            
            if matches_keywords(name + " " + description):
                jobs_found.append({
                    "platform": "Dework",
                    "title": name[:100],
                    "url": task.get('permalink') or f"https://app.dework.xyz/task/{task_id}",
                    "budget": "Check link"
                })
            
            seen_jobs.add(task_id)
        
        print(f"[Dework] Checked, found {len(jobs_found)} matching jobs")
        
    except Exception as e:
        print(f"[Dework Error] {e}")
    
    return jobs_found

def check_gitcoin(seen_jobs):
    """監控 Gitcoin Bounties"""
    jobs_found = []
    
    # Gitcoin Explorer API
    url = "https://gitcoin.co/api/v0.1/bounties/?network=mainnet&idx_status=open&order_by=-web3_created"
    
    try:
        resp = requests.get(url, timeout=15)
        bounties = resp.json() if resp.status_code == 200 else []
        
        for bounty in bounties[:30]:  # 只看前 30 個
            bounty_id = str(bounty.get('pk', ''))
            if not bounty_id or bounty_id in seen_jobs:
                continue
            
            title = bounty.get('title', '')
            description = bounty.get('issue_description', '') or ''
            
            if matches_keywords(title + " " + description):
                value = bounty.get('value_true', 0)
                jobs_found.append({
                    "platform": "Gitcoin",
                    "title": title[:100],
                    "url": bounty.get('url', ''),
                    "budget": f"${value:.2f}" if value else "Check link"
                })
            
            seen_jobs.add(bounty_id)
        
        print(f"[Gitcoin] Checked, found {len(jobs_found)} matching jobs")
        
    except Exception as e:
        print(f"[Gitcoin Error] {e}")
    
    return jobs_found

# ========== 主程式 ==========

def main(single_run=False):
    print(f"[{datetime.now()}] Starting Web3 Job Monitor...")
    
    seen_jobs = load_seen_jobs()
    all_jobs = []
    
    # 檢查各平台
    all_jobs.extend(check_laborx(seen_jobs))
    all_jobs.extend(check_dework(seen_jobs))
    all_jobs.extend(check_gitcoin(seen_jobs))
    
    # 發送通知
    for job in all_jobs:
        message = f"""🎯 <b>新 Web3 案件！</b>

📍 平台: {job['platform']}
📋 標題: {job['title']}
💰 預算: {job['budget']}
🔗 連結: {job['url']}

⏰ {datetime.now().strftime('%Y-%m-%d %H:%M')}
💡 <i>快去投標！— 伊凡 🦞</i>"""
        
        send_telegram(message)
        print(f"[Notified] {job['platform']}: {job['title'][:50]}...")
    
    # 儲存已看過的任務
    save_seen_jobs(seen_jobs)
    
    print(f"[Done] Found {len(all_jobs)} new matching jobs")
    
    if not single_run:
        # 持續運行模式
        import time
        while True:
            time.sleep(1800)  # 30 分鐘
            main(single_run=True)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('--single-run', action='store_true', help='Run once and exit')
    args = parser.parse_args()
    
    main(single_run=args.single_run)
