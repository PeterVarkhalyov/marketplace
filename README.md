# Marketplace (SkyStore)

Учебный интернет-каталог. Проект содержит категории и продукты,
панель администрирования, страницу контактной информации и форму обратной
связи. Данные хранятся в PostgreSQL, а интерфейс оформлен с помощью Bootstrap.

## Возможности

- хранение категорий, продуктов и контактных данных в базе данных;
- управление данными через панель администрирования Django;
- вывод пяти последних созданных продуктов в консоль при открытии главной
  страницы;
- отображение на странице контактов данных, добавленных через админку;
- форма обратной связи с CSRF-защитой и серверной валидацией;
- загрузка тестового каталога из JSON-фикстуры;
- кастомная management-команда для очистки и заполнения каталога;
- поддержка изображений продуктов;
- адаптивное оформление на Bootstrap 5.

## Технологии

- Python 3.12 или новее;
- Django 6.1;
- PostgreSQL;
- Psycopg 2;
- Pillow;
- Bootstrap 5.3;
- Poetry.

## Установка

1. Перейдите в каталог проекта:

   ```powershell
   cd marketplace
   ```

2. Установите зависимости:

   ```powershell
   poetry install
   ```

3. Создайте локальный файл переменных окружения:

   ```powershell
   Copy-Item .env.example .env
   ```

4. Заполните `.env`:

   ```dotenv
   DJANGO_SECRET_KEY=your-secret-key
   DJANGO_DEBUG=True

   DB_HOST=localhost
   DB_PORT=5432
   DB_NAME=marketplace
   DB_USER=postgres
   DB_PASSWORD=your-password
   ```

5. Убедитесь, что PostgreSQL запущен, а указанная база данных создана.

6. Примените миграции:

   ```powershell
   poetry run python manage.py migrate
   ```

7. Создайте администратора:

   ```powershell
   poetry run python manage.py createsuperuser
   ```

## Запуск

Запустите сервер разработки:

```powershell
poetry run python manage.py runserver
```

После запуска приложение доступно по адресу
<http://127.0.0.1:8000/>.

## Тестовые данные

Для заполнения каталога выполните:

```powershell
poetry run python manage.py add_test_products
```

Команда удаляет все существующие продукты и категории, после чего загружает
данные из `catalog/fixtures/catalog_test_data.json`. Контактные данные команда
не удаляет.

Фикстуру можно загрузить напрямую:

```powershell
poetry run python manage.py loaddata catalog_test_data
```

Прямой запуск `loaddata` не очищает таблицы перед загрузкой.

## Работа с контактами

1. Откройте <http://127.0.0.1:8000/admin/>.
2. Авторизуйтесь с учётными данными суперпользователя.
3. Добавьте запись в разделе «Контакты».
4. Откройте <http://127.0.0.1:8000/contacts/>.

Страна, ИНН и адрес из созданных записей будут выведены в таблице на странице
контактов.

## Маршруты

| Адрес | Назначение |
| --- | --- |
| `/` | Главная страница каталога |
| `/contacts/` | Контактные данные и форма обратной связи |
| `/admin/` | Панель администрирования Django |

## Структура проекта

```text
marketplace/
├── catalog/
│   ├── fixtures/                   	# JSON-фикстуры
│   │	└── catalog_test_data.json  	# Тестовые данные
│   ├── management/			       		# Пользовательские команды Django
│   │	├── commands/               
│   │	│	├── __init__.py				
│   │	│	└── add_test_products.py	# Модуль кастомных команд.
│   │	└── __init__.py					
│   ├── migrations/                 	# Миграции приложения
│   │	├── 0001_initial.py 			# Инициализирующая миграция
│   │	├── 0002_contact.py 			# Миграция добавления контактных данных
│   │	└── __init__.py					
│   ├── static/			             	# Стили и другие статические файлы
│   │	└── catalog/					# Статические файлы проекта Catalog	               
│   │		├── css/					# Стили проекта Catalog	               
│   │		└── scrins/					# Cкриншоты проверки Задания №5 Домашнего задания 23
│   ├── templates/                  	# HTML-шаблоны
│   ├── __init__.py					
│   ├── admin.py                    	# Настройки панели администратора
│   ├── apps.py                    		
│   ├── forms.py                    	# Форма обратной связи
│   ├── models.py                   	# Category, Product и Contact
│   ├── tests.py                    	
│   ├── urls.py                     	# Маршруты приложения
│   └── views.py                    	# Контроллеры страниц
├── config/
│   ├── __init__.py					
│   ├── asgi.py
│   ├── settings.py                 	# Настройки Django
│   ├── urls.py                     	# Корневые маршруты
│   └── wsgi.py
├── .env.example                    	# Шаблон переменных окружения
├── .flake8
├── .gitignore
├── manage.py
├── poetry.lock
├── pyproject.toml
└── README.md
```
## Задания №5 Домашнего задания №23
В директории `catalog/static/catalog/scrins/` сохранены скриншоты для проверки выполнения задания:
| Скриншот | Назначение |
| --- | --- |
| 001_enter_Django_shell.png | Войдите в Django shell |
| 002_add_category.png | Создайте несколько категорий |
| 003_view_categories.png | Получите все категории |
| 004_add_product.png | Создайте несколько продуктов |
| 005_view_products.png | Получите все продукты |
| 006_find_all_products_in_category.png | Найдите все продукты в определенной категории |
| 007_update_price_for_product.png | Обновите цену для определенного продукта |
| 008_new_view_product.png | Получите все продукты |
| 009_remove_product.png | Удалите продукт |
 

## Проверка проекта

Системная проверка Django:

```powershell
poetry run python manage.py check
```

Запуск тестов:

```powershell
poetry run python manage.py test
```

Проверка стиля:

```powershell
poetry run black --check .
poetry run flake8 .
```

## Примечания

- Данные формы обратной связи выводятся в консоль и не сохраняются в базе.
- Пять последних продуктов также выводятся в консоль сервера при открытии
  главной страницы.
- Перед публикацией необходимо отключить режим отладки, задать безопасный
  `DJANGO_SECRET_KEY` и настроить раздачу статических и медиафайлов.
