# Cron Schedule

## Setup

Edit your crontab:
```bash
crontab -e
```

## Example: Single Client

```cron
# Weekly plan — Monday 6:00 AM
0 6 * * 1  /home/aung/Projects/blogger/scripts/plan.sh example >> /home/aung/Projects/blogger/clients/example/cron.log 2>&1

# Daily generation — 8:00 AM, generate all planned posts for today
0 8 * * *  /home/aung/Projects/blogger/scripts/batch.sh example >> /home/aung/Projects/blogger/clients/example/cron.log 2>&1
```

## Example: Multiple Clients (staggered)

```cron
# --- Client A ---
0 6  * * 1  /home/aung/Projects/blogger/scripts/plan.sh client-a >> /home/aung/Projects/blogger/clients/client-a/cron.log 2>&1
0 8  * * *  /home/aung/Projects/blogger/scripts/batch.sh client-a 5 >> /home/aung/Projects/blogger/clients/client-a/cron.log 2>&1

# --- Client B ---
0 7  * * 1  /home/aung/Projects/blogger/scripts/plan.sh client-b >> /home/aung/Projects/blogger/clients/client-b/cron.log 2>&1
0 10 * * *  /home/aung/Projects/blogger/scripts/batch.sh client-b 5 >> /home/aung/Projects/blogger/clients/client-b/cron.log 2>&1

# --- Client C ---
0 7  * * 1  /home/aung/Projects/blogger/scripts/plan.sh client-c >> /home/aung/Projects/blogger/clients/client-c/cron.log 2>&1
0 12 * * *  /home/aung/Projects/blogger/scripts/batch.sh client-c 5 >> /home/aung/Projects/blogger/clients/client-c/cron.log 2>&1
```

## Notes

- Stagger client times to avoid running multiple Claude Code instances simultaneously
- Each batch run generates posts sequentially (one at a time)
- Logs go to each client's directory for easy review
- `batch.sh` accepts an optional count argument (e.g., `5` for 5 posts max)
- If no count is given, it generates all planned posts for today

## Verifying Cron

```bash
# List current cron jobs
crontab -l

# Check if cron service is running
systemctl status cron

# Watch logs in real time
tail -f /home/aung/Projects/blogger/clients/example/cron.log
```
