<img src="photo_2026-01-06_19-32-49.jpg" width="300">

# DJANGO LIBRARY SERVICE
This service manage library activity, such as bookkeeping, control borrowing, stores users data

## Installing / Getting started
 Firstly you need to install venv and activate with installing requirements
```shell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt	
```

### Initial Configuration
To make a migrate model to db you should
```shell
python manage.py makemigrations
python manage.py migrate
```

You can import test data with test_user login: user@user.user, password: useruser
```shell
python manage.py loaddata library_db.json
```

### Deploying / Publishing

To read a detailed documentation you can use a SWAGGER documentation
http://127.0.0.1:8000/api/schema/swagger-ui/

To post a message of new borrowing to chat you can use TELEGRAM BOT:
1) You need to create own BOT with BotFather
2) You need to get a BOT API access token and put in .env file
3) Then push a start message /start and get you CHAT ID with this link
    https://api.telegram.org/bot<token>/getMe
4) Then put your CHAT ID in .env file

To deploy this app you can use command:
```shell
python manage.py runserver
```

To run with Docker use commands:
```shell
docker build py-django-library-service:latest
docker run -p 8000:8000 py-django-library-service:latest
```

## Features

* CRUD Books
* CRUD Users
* CRUD Borrowings
* JWT authentication
* Permissions
* Filtering by is_active field and user_id (user_id filtering only for is_staff users)
* DJANGO FRAMEWORK
* TELEGRAM BOT notification
* SWAGGER documentation
