# Cron Schedule

## Setup

Edit your crontab:
```bash
crontab -e
```

## Full Pipeline: Plan → Generate → Publish

The daily workflow is:
1. **Plan** (weekly) — creates the schedule from keyword bank
2. **Batch** (daily) — generates all planned posts for today
3. **Publish** (daily) — pushes all generated posts to the backend API

## Example: Single Client

```cron
# Weekly plan — Monday 6:00 AM (3 posts per day)
0 6 * * 1  /home/aung/Projects/blogger/scripts/plan.sh freshcars 3 >> /home/aung/Projects/blogger/clients/freshcars/cron.log 2>&1

# Daily generation — 8:00 AM, generate all planned posts for today
0 8 * * *  /home/aung/Projects/blogger/scripts/batch.sh freshcars >> /home/aung/Projects/blogger/clients/freshcars/cron.log 2>&1

# Daily publish — 12:00 PM, publish all generated posts for today
0 12 * * *  /home/aung/Projects/blogger/scripts/publish.sh freshcars >> /home/aung/Projects/blogger/clients/freshcars/cron.log 2>&1
```

Stagger generate and publish so Claude has time to finish generating before publish runs.

## Example: Multiple Clients (staggered)

```cron
# --- FreshCars ---
0 6  * * 1  /home/aung/Projects/blogger/scripts/plan.sh freshcars 3 >> /home/aung/Projects/blogger/clients/freshcars/cron.log 2>&1
0 8  * * *  /home/aung/Projects/blogger/scripts/batch.sh freshcars >> /home/aung/Projects/blogger/clients/freshcars/cron.log 2>&1
0 12 * * *  /home/aung/Projects/blogger/scripts/publish.sh freshcars >> /home/aung/Projects/blogger/clients/freshcars/cron.log 2>&1

# --- Client B ---
0 7  * * 1  /home/aung/Projects/blogger/scripts/plan.sh client-b 3 >> /home/aung/Projects/blogger/clients/client-b/cron.log 2>&1
0 10 * * *  /home/aung/Projects/blogger/scripts/batch.sh client-b >> /home/aung/Projects/blogger/clients/client-b/cron.log 2>&1
0 14 * * *  /home/aung/Projects/blogger/scripts/publish.sh client-b >> /home/aung/Projects/blogger/clients/client-b/cron.log 2>&1

# --- Client C ---
0 7  * * 1  /home/aung/Projects/blogger/scripts/plan.sh client-c 3 >> /home/aung/Projects/blogger/clients/client-c/cron.log 2>&1
0 12 * * *  /home/aung/Projects/blogger/scripts/batch.sh client-c >> /home/aung/Projects/blogger/clients/client-c/cron.log 2>&1
0 16 * * *  /home/aung/Projects/blogger/scripts/publish.sh client-c >> /home/aung/Projects/blogger/clients/client-c/cron.log 2>&1
```

## Manual Publishing

```bash
# Publish all generated posts for today
./scripts/publish.sh freshcars

# Publish a specific post
./scripts/publish.sh freshcars cheap-car-rental-singapore-affordable-rates-2026
```

## Notes

- Stagger client times to avoid running multiple Claude Code instances simultaneously
- Each batch run generates posts sequentially (one at a time)
- Publish runs quickly (no Claude needed — just API calls)
- Leave 2-4 hours between batch and publish so generation finishes
- Logs go to each client's directory for easy review
- Each client needs a `publish-config.json` with their API credentials

## Verifying Cron

```bash
# List current cron jobs
crontab -l

# Check if cron service is running
systemctl status cron

# Watch logs in real time
tail -f /home/aung/Projects/blogger/clients/freshcars/cron.log
```
