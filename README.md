# Django Pet Project

Учебный проект, демонстрирующий возможности Django и Django REST Framework.

Проект состоит из нескольких независимых приложений и охватывает большинство основных возможностей Django:

- аутентификация пользователей;
- работа с ORM;
- Class Based Views;
- Django REST Framework;
- кеширование страниц и данных (Redis);
- загрузка файлов;
- работа с изображениями;
- права доступа и Permissions;
- RSS Feed;
- экспорт данных;
- фильтрация и поиск;
- работа с Cookie и Session.

---

# Стек технологий

- Python 3
- Django
- Django REST Framework
- Redis
- SQLite
- Pillow
- django-filter

---


# Приложения

## Blog App

Небольшой блог с поддержкой RSS.

### Возможности

- просмотр списка статей;
- просмотр отдельной статьи;
- RSS-лента последних публикаций;
- отображение даты публикации.

Используемые технологии:

- Generic Views
- RSS Feed
- ORM

---

## Authentication (myauth)

Приложение для работы с пользователями.

### Возможности

- регистрация пользователя;
- авторизация;
- выход из аккаунта;
- просмотр собственного профиля;
- редактирование профиля;
- загрузка аватара;
- разграничение прав доступа;
- работа с Cookie;
- работа с Session.

Используемые технологии

- Django Authentication
- LoginRequiredMixin
- PermissionRequiredMixin
- UserPassesTestMixin
- Sessions
- Cookies
- Generic Views

---

## Shop App

Небольшой интернет-магазин.

### Возможности

#### Работа с товарами

- список товаров;
- просмотр товара;
- создание товара;
- редактирование товара;
- мягкое удаление (Soft Delete);
- загрузка изображений товара.

#### Заказы

- список заказов;
- просмотр заказа;
- просмотр заказов конкретного пользователя;
- экспорт заказов пользователя в JSON;
- разграничение доступа к заказам.

#### REST API

Реализован полноценный CRUD через Django REST Framework.

Возможности API:

- получение списка товаров;
- получение товара;
- создание;
- изменение;
- удаление;
- поиск;
- фильтрация;
- сортировка.

#### Импорт / экспорт

- экспорт товаров в CSV;
- импорт товаров из CSV.


# Deployment

Проект подготовлен к развертыванию в контейнеризированной среде.

## Docker

Реализован Dockerfile для сборки приложения.

Во время сборки:

- устанавливается Python 3.12;
- устанавливаются зависимости проекта;
- копируется исходный код;
- приложение запускается через Gunicorn.

---

## Docker Compose

Добавлен docker-compose.yml.

Позволяет:

- собрать приложение одной командой;
- пробросить порт 8000;
- подключить файл `.env`;
- сохранить SQLite-базу данных вне контейнера;
- автоматически перезапускать контейнер при сбоях;
- ограничивать размер логов контейнера.

Запуск:

```bash
docker compose up --build
```

---

## Production Configuration

Проект подготовлен для запуска в production-режиме.

Настройки вынесены в переменные окружения:

- `DJANGO_SECRET_KEY`
- `DJANGO_DEBUG`
- `DJANGO_ALLOWED_HOSTS`
- `DJANGO_LOGLEVEL`

Используется Gunicorn как WSGI-сервер.

# Используемые возможности Django

В проекте используются

- Django ORM
- Generic Views
- Class Based Views
- Django REST Framework
- ModelViewSet
- Authentication
- Permissions
- Sessions
- Cookies
- File Upload
- Image Upload
- Redis Cache
- Template Cache
- Low-Level Cache API
- RSS Feed
- Pagination
- Filtering
- Searching
- Ordering
- JSON API