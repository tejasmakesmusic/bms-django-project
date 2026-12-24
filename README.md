# Business management system

A small Django app for keeping clients, invoices, sales and stock in one place. It runs in Django's admin, so there is nothing to build.

![The invoice list with sample data](docs/invoices.png)

## What it does

- Keeps clients with their address, contact details and GST number.
- Creates invoices with line items, payment terms, a due date and a status.
- Adds up each invoice, keeping rupees and dollars separate.
- Tracks stock, with its price and value.
- Lets you search and filter every list.

## Run it

You need Python 3.10 or newer. It uses SQLite, so there is no database to set up.

```bash
git clone https://github.com/tejasmakesmusic/bms-django-project.git
cd bms-django-project

python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cd bms/src
python manage.py migrate
python manage.py load_sample_data
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000 and sign in with the account you just made. The sample clients and invoices are invented. Skip `load_sample_data` to start empty.

## Run the tests

```bash
cd bms/src
python manage.py test
```

## Settings

All optional. Set them as environment variables.

| Variable | What it does | If not set |
|---|---|---|
| `DB_NAME` | Uses PostgreSQL with this database name | SQLite |
| `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` | PostgreSQL login and address | no login, `localhost`, `5432` |
| `DJANGO_DEBUG` | Set to `0` to turn debug off | `1` |
| `DJANGO_SECRET_KEY` | Needed when debug is off | a local-only value |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated addresses the site answers on | `localhost,127.0.0.1` |

For PostgreSQL, install `requirements-postgres.txt` instead.

## Where things are

```text
bms/src/
  BMSProject/settings.py        settings
  invoiceapp/models.py          clients, invoices, sales and stock
  invoiceapp/admin.py           the screens
  invoiceapp/tests.py           tests
  invoiceapp/management/        the sample data command
```

## About

Started in 2021 and tidied up in 2026 so that anyone can run it. It's a small project to learn from or build on, not accounting software.

## Licence

[MIT](LICENSE). Use it for anything, as long as you keep the copyright notice.
