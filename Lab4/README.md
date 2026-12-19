# Lab4

Генерация текста с помощью дообученной DistilGPT2.

## Подготовка

Перед запуском требуется скачать дообученную модель по ссылке:
https://drive.google.com/file/d/172JEyaFZYa5bTi3m8-W5k5zM2zBdXNIS/view?usp=sharing

После скачивания архив необходимо распаковать в корне 4 лабораторной, с подтверждением замены пустой папки model.

## Запуск локально (из корня)

Установить зависимости:

```bash
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -r ./app/requirements.txt
```

Запустить сервер:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## Запуск через Docker

Собрать образ:

```bash
docker build -t gpt .
```

Запустить контейнер:

```bash
docker run -d --name gpt -p 8000:8000 gpt
```

## Проверка и старт

После успешного запуска стоит перейти на адрес
http://localhost:8000/health и проверить наличие true и 200.

Если модель доступна, то по адресу
http://localhost:8000/ будет доступен веб-интерфейс, в котором можно удобно сгенерировать текст по заданному промту (промт будет началом генеративного текста).