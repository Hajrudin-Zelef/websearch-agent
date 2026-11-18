# Runbook — memoire / OOM

1. `docker stats --no-stream websearch-agent` : comparer a la limite (1 GiB).
2. `docker inspect websearch-agent --format '{{.HostConfig.Memory}}'`.
3. Chercher `oom` : `dmesg | grep -i oom` ou `docker events`.
4. Reduire la concurrence (sources) ou augmenter `memory` dans `docker-compose.yml`.
5. Reindexer hors pointe ; surveiller `corpus.index.end.seconds`.
