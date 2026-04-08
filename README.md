# VPe05 — Мониторинг и логирование (Loki + Grafana)

Короткий учебный проект по развёртыванию **Loki + Grafana** в Docker, отправке логов из Python-приложения и визуализации логов в Grafana.

Проект для домашнего задания по уроку **VPe05. Кейс 2: Мониторинг и логирование (Loki + Grafana)**.

## Что реализовано

### Часть 1. Развёртывание стека и подключение источника
- `docker-compose.yml` с двумя сервисами:
  - `loki`
  - `grafana`
- Grafana доступна на `http://localhost:3000`
- Loki доступен на `http://localhost:3100`
- Data Source **Loki** подключается по адресу `http://loki:3100`

### Часть 2. Визуализация логов в Grafana
Создан дашборд **Loki Logs Dashboard** с двумя панелями:
1. **Последние логи** по метке `{app="my_app"}`
2. **Круговая диаграмма** распределения логов по `level`

### Часть 3. Интеграция отправки логов
В тестовое приложение добавлена функция:
- `send_log_to_loki`

Она делает `POST` на:
- `/loki/api/v1/push`

И отправляет логи напрямую в Loki без Promtail.

---

## Структура проекта

- `docker-compose.yml` — запуск Loki и Grafana
- `loki-config.yaml` — конфигурация Loki
- `grafana/provisioning/datasources/loki.yaml` — Data Source для Grafana
- `grafana/provisioning/dashboards/dashboard.yaml` — провижининг дашбордов
- `grafana/dashboards/loki-dashboard.json` — готовый дашборд Grafana
- `main.py` — тестовое приложение-эмулятор с функцией `send_log_to_loki`
- `requirements.txt` — зависимости Python

---

## Запуск

### 1. Поднять Loki + Grafana

```bash
docker compose up -d
```

### 2. Проверить контейнеры

```bash
docker compose ps
```

### 3. Открыть Grafana

- URL: `http://localhost:3000`
- Логин: `admin`
- Пароль: `admin`

---

## Запуск тестового приложения

Установить зависимости:

```bash
pip install -r requirements.txt
```

Запустить эмулятор:

```bash
python main.py
```

По умолчанию приложение отправляет логи в:

- `http://localhost:3100/loki/api/v1/push`

---

## Что отправляет тестовое приложение

Приложение эмулирует работу сервиса и отправляет в Loki:
- рыночные события;
- торговые события;
- системные события.

Используются labels:
- `app="my_app"`
- `service="crypto-backend"`
- `level="INFO|WARNING|ERROR"`

---

## Проверка в Grafana

После запуска `main.py` в Grafana можно:
- открыть **Explore** и выполнить запрос:

```logql
{app="my_app"}
```

- либо открыть готовый дашборд **Loki Logs Dashboard**.

---

## Пример запроса для круговой диаграммы

```logql
sum by (level) (count_over_time({app="my_app"}[$__range]))
```
