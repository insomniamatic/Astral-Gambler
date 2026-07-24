# Astral Gambler Bot 🎰✨

A fun Discord gambling bot with various games and utilities!

## Features

- **Slots Game** - Spin to win with 3-5x multipliers
- **Dice Game** - Guess the dice roll (6x multiplier)
- **Coin Flip** - Bet on heads or tails (2x multiplier)
- **Roulette** - Higher or lower guessing game (3x multiplier)
- **Daily Rewards** - Get 100 free ASTR coins daily
- **Leaderboard** - See top winners
- **AFK Command** - Change your nickname to AFK status

## Commands

```
Astra balance          - Check your ASTR coin balance
Astra slots <bet>      - Play slots machine
Astra dice <bet> <1-6> - Guess the dice roll
Astra coinflip <bet>   - Flip a coin (defaults to heads)
Astra roulette <bet>   - Higher or lower game (defaults to higher)
Astra daily            - Get daily coins
Astra leaderboard      - See top 10 richest players
Astra afk              - Set AFK status on your name
Astra help             - Show all commands
```

## Setup for Mobile

### Option 1: Heroku (Free)
1. Create account at [heroku.com](https://heroku.com)
2. Download Heroku CLI
3. Clone this repo: `git clone https://github.com/insomniamatic/astral-gambler.git`
4. `cd astral-gambler`
5. `heroku login`
6. `heroku create your-app-name`
7. Set token: `heroku config:set DISCORD_TOKEN=your_token_here`
8. `git push heroku main`

### Option 2: Replit (Free)
1. Go to [replit.com](https://replit.com)
2. Import from GitHub: `insomniamatic/astral-gambler`
3. Add `DISCORD_TOKEN` secret
4. Click Run
5. Use UptimeRobot to ping every 5 minutes (keep it running)

### Option 3: Railway (Free tier available)
1. Go to [railway.app](https://railway.app)
2. Connect GitHub account
3. Create new project from this repo
4. Add `DISCORD_TOKEN` environment variable
5. Deploy!

## Starting Balance

Each user starts with **500 ASTR coins**!

## 24/7 Uptime Setup (UptimeRobot)

For free 24/7 uptime:
1. Go to [uptimerobot.com](https://uptimerobot.com)
2. Create free account
3. Click "+ Add Monitor"
4. Select "HTTP(s)"
5. Enter your bot's URL (from Heroku/Replit/Railway)
6. Set interval to 5 minutes
7. Save!

---

Made with 💰✨ by Astral Gambler
