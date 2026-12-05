.PHONY: dev prod-up prod-down prod-pull logs test preflight backup restore clean

PROD_COMPOSE := docker compose -f docker-compose.prod.yml
DEV_COMPOSE := docker compose -f docker-compose.yml

dev:
	$(DEV_COMPOSE) up --build

prod-up:
	$(PROD_COMPOSE) up -d --build

prod-down:
	$(PROD_COMPOSE) down

prod-pull:
	$(PROD_COMPOSE) pull
	$(PROD_COMPOSE) up -d --remove-orphans

logs:
	$(PROD_COMPOSE) logs -f --timestamps

test:
	./scripts/docker_ops.sh test

preflight:
	python3 scripts/preflight_check.py

backup:
	./scripts/backup_db.sh

restore:
	./scripts/docker_ops.sh restore $(FILE)

clean:
	docker image prune -f
	docker builder prune -f
