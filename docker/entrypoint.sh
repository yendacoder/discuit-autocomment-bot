#!/bin/bash

CRON_SCHEDULE="${CRON_SCHEDULE:-* * * * *}"

printenv | grep -v "no_proxy" > /etc/environment

echo "$CRON_SCHEDULE . /etc/environment; cd /app && /usr/local/bin/python main.py >> /var/log/cron.log 2>&1" > /etc/cron.d/main-cron

chmod 0644 /etc/cron.d/main-cron
crontab /etc/cron.d/main-cron
touch /var/log/cron.log

service cron start

tail -f /var/log/cron.log
