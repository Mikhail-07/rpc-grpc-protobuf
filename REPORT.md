# Отчет: Глоссарий терминов WebGL/WebGPU на gRPC

## Описание проекта

Проект представляет собой систему глоссария терминов по тематике WebGL/WebGPU, реализованную с использованием технологии gRPC и Protocol Buffers. Система состоит из двух сервисов:

1. **glossary_service** - gRPC сервер для работы с терминами
2. **web_interface** - веб-интерфейс на Flask для отображения терминов

## Архитектура системы

```
┌─────────────────┐         gRPC          ┌──────────────────┐
│  web_interface  │ ◄──────────────────►  │ glossary_service │
│    (Flask)      │    (localhost:50051)  │   (gRPC Server)  │
│   Port: 5000    │                        │   Port: 50051    │
└─────────────────┘                        └──────────────────┘
         │                                          │
         │                                          ▼
         │                                  ┌──────────────┐
         │                                  │  SQLite DB   │
         │                                  │ glossary.db  │
         │                                  └──────────────┘
         │
         ▼
  ┌──────────┐
  │  Browser │
  └──────────┘
```

### Компоненты системы

- **Protocol Buffers** (`protobufs/glossary.proto`) - определение структуры данных и API
- **gRPC сервер** (`glossary_service/glossary.py`) - серверная реализация API
- **База данных** - SQLite с использованием SQLAlchemy ORM
- **Веб-интерфейс** - Flask приложение с HTML шаблонами

## Структура проекта

```
glossary_grpc_project/
├── protobufs/
│   └── glossary.proto              # Protobuf схема
├── glossary_service/
│   ├── glossary.py                 # gRPC сервер
│   ├── database.py                 # Настройка SQLAlchemy
│   ├── models.py                   # Модель Term
│   ├── init_db.py                  # Инициализация БД с терминами
│   ├── glossary_pb2.py             # Сгенерированный код (после генерации)
│   ├── glossary_pb2_grpc.py        # Сгенерированный gRPC код
│   ├── requirements.txt            # Зависимости сервиса
│   └── glossary.db                 # SQLite база данных (создается автоматически)
├── web_interface/
│   ├── app.py                      # Flask приложение
│   ├── templates/
│   │   └── index.html              # HTML шаблон
│   ├── glossary_pb2.py             # Сгенерированный код
│   ├── glossary_pb2_grpc.py        # Сгенерированный gRPC код
│   └── requirements.txt            # Зависимости веб-интерфейса
├── generate_proto.sh               # Скрипт генерации (Linux/Mac)
├── generate_proto.bat              # Скрипт генерации (Windows)
└── REPORT.md                       # Этот файл
```

## Установка и настройка

### Требования

- Python 3.8+
- pip (менеджер пакетов Python)

### Шаг 1: Установка зависимостей

#### Для glossary_service:

```bash
cd glossary_grpc_project/glossary_service
pip install -r requirements.txt
```

#### Для web_interface:

```bash
cd glossary_grpc_project/web_interface
pip install -r requirements.txt
```

### Шаг 2: Генерация protobuf кода

Перед запуском сервисов необходимо сгенерировать Python код из `.proto` файла.

**На Windows:**
```bash
cd glossary_grpc_project
generate_proto.bat
```

**На Linux/Mac:**
```bash
cd glossary_grpc_project
chmod +x generate_proto.sh
./generate_proto.sh
```

**Или вручную:**

```bash
# Для glossary_service
cd glossary_service
python -m grpc_tools.protoc -I../protobufs --python_out=. --grpc_python_out=. ../protobufs/glossary.proto

# Для web_interface
cd ../web_interface
python -m grpc_tools.protoc -I../protobufs --python_out=. --grpc_python_out=. ../protobufs/glossary.proto
```

После выполнения должны появиться файлы:
- `glossary_service/glossary_pb2.py`
- `glossary_service/glossary_pb2_grpc.py`
- `web_interface/glossary_pb2.py`
- `web_interface/glossary_pb2_grpc.py`

### Шаг 3: Инициализация базы данных

```bash
cd glossary_grpc_project/glossary_service
python init_db.py
```

Ожидаемый вывод:
```
Успешно добавлено 15 терминов в базу данных.
```

База данных `glossary.db` будет создана в директории `glossary_service/`.

## Запуск сервисов

### Запуск gRPC сервера (glossary_service)

В первом терминале:

```bash
cd glossary_grpc_project/glossary_service
python glossary.py
```

Ожидаемый вывод:
```
Glossary gRPC Server started, listening on port 50051
```

Сервер будет слушать на порту 50051.

### Запуск веб-интерфейса (web_interface)

Во втором терминале:

```bash
cd glossary_grpc_project/web_interface
python app.py
```

Или:

```bash
cd glossary_grpc_project/web_interface
flask run
```

Веб-интерфейс будет доступен по адресу: `http://localhost:5000`

## Использование

### Веб-интерфейс

1. Откройте браузер и перейдите на `http://localhost:5000`
2. На главной странице отобразятся все термины из базы данных
3. Используйте поисковую строку для поиска терминов по ключевому слову или описанию
4. Результаты поиска обновляются в реальном времени

### gRPC API

Система предоставляет следующие gRPC методы:

#### 1. GetTerm - Получение термина по ключевому слову

**Запрос:**
```python
from glossary_pb2 import GetTermRequest
from glossary_pb2_grpc import GlossaryServiceStub
import grpc

channel = grpc.insecure_channel('localhost:50051')
stub = GlossaryServiceStub(channel)

request = GetTermRequest(keyword="WebGL")
response = stub.GetTerm(request)
print(f"Keyword: {response.term.keyword}")
print(f"Description: {response.term.description}")
```

**Ответ:**
```
Keyword: WebGL
Description: Web Graphics Library - JavaScript API для рендеринга 2D и 3D графики в браузере без использования плагинов.
```

#### 2. ListTerms - Получение всех терминов

**Запрос:**
```python
from glossary_pb2 import ListTermsRequest

request = ListTermsRequest()
response = stub.ListTerms(request)
print(f"Всего терминов: {len(response.terms)}")
for term in response.terms:
    print(f"- {term.keyword}")
```

#### 3. SearchTerms - Поиск терминов

**Запрос:**
```python
from glossary_pb2 import SearchTermsRequest

request = SearchTermsRequest(query="Shader")
response = stub.SearchTerms(request)
print(f"Найдено терминов: {len(response.terms)}")
for term in response.terms:
    print(f"- {term.keyword}: {term.description[:50]}...")
```

#### 4. AddTerm - Добавление нового термина

**Запрос:**
```python
from glossary_pb2 import AddTermRequest

request = AddTermRequest(
    keyword="Ray Tracing",
    description="Техника рендеринга для реалистичного отображения света и теней"
)
response = stub.AddTerm(request)
if response.success:
    print(f"Термин '{response.term.keyword}' успешно добавлен (ID: {response.term.id})")
```

## Примеры работы

### Пример 1: Получение всех терминов через веб-интерфейс

1. Откройте `http://localhost:5000`
2. На странице отобразятся все 15 терминов из базы данных
3. Каждый термин отображается в виде карточки с названием и описанием

### Пример 2: Поиск термина

1. В поисковой строке введите "Shader"
2. Отобразятся все термины, содержащие слово "Shader" в названии или описании:
   - Vertex Shader
   - Fragment Shader
   - Shader
   - Compute Shader

### Пример 3: Использование gRPC API из Python

Создайте файл `test_client.py`:

```python
import grpc
from glossary_pb2 import GetTermRequest, ListTermsRequest, SearchTermsRequest
from glossary_pb2_grpc import GlossaryServiceStub

channel = grpc.insecure_channel('localhost:50051')
stub = GlossaryServiceStub(channel)

# Получить конкретный термин
print("=== Получение термина WebGL ===")
request = GetTermRequest(keyword="WebGL")
response = stub.GetTerm(request)
print(f"Keyword: {response.term.keyword}")
print(f"Description: {response.term.description}\n")

# Получить все термины
print("=== Список всех терминов ===")
request = ListTermsRequest()
response = stub.ListTerms(request)
print(f"Всего терминов: {len(response.terms)}\n")

# Поиск терминов
print("=== Поиск по запросу 'GPU' ===")
request = SearchTermsRequest(query="GPU")
response = stub.SearchTerms(request)
for term in response.terms:
    print(f"- {term.keyword}")
```

Запустите:
```bash
cd glossary_grpc_project
python test_client.py
```

## Технические детали

### Protocol Buffers схема

Определения сообщений находятся в `protobufs/glossary.proto`:

- `Term` - структура термина (id, keyword, description)
- `GetTermRequest/Response` - получение термина
- `ListTermsRequest/Response` - список всех терминов
- `SearchTermsRequest/Response` - поиск терминов
- `AddTermRequest/Response` - добавление термина

### База данных

- **Тип:** SQLite
- **ORM:** SQLAlchemy
- **Таблица:** `terms`
  - `id` (INTEGER, PRIMARY KEY)
  - `keyword` (STRING, UNIQUE, INDEXED)
  - `description` (STRING)

### Портовая конфигурация

- **glossary_service:** порт 50051 (gRPC)
- **web_interface:** порт 5000 (HTTP)

Для изменения хоста glossary_service в web_interface используйте переменную окружения:
```bash
export GLOSSARY_HOST=localhost  # Linux/Mac
set GLOSSARY_HOST=localhost     # Windows
```

## Возможные проблемы и решения

### Проблема: ModuleNotFoundError: No module named 'grpc_tools'

**Решение:**
```bash
pip install grpcio-tools
```

### Проблема: База данных не создается

**Решение:**
Убедитесь, что вы запустили `init_db.py` и что у вас есть права на запись в директорию.

### Проблема: Порт 50051 уже занят

**Решение:**
Измените порт в `glossary.py`:
```python
server.add_insecure_port("[::]:50052")  # Изменить на другой порт
```

И обновите `web_interface/app.py`:
```python
glossary_channel = grpc.insecure_channel(f"{glossary_host}:50052")
```

### Проблема: gRPC клиент не может подключиться

**Решение:**
1. Убедитесь, что glossary_service запущен
2. Проверьте, что порты не заблокированы файрволом
3. Проверьте переменную окружения `GLOSSARY_HOST`

## Заключение

Проект успешно демонстрирует использование gRPC и Protocol Buffers для создания микросервисной архитектуры. Система позволяет эффективно работать с терминами глоссария через gRPC API и предоставляет удобный веб-интерфейс для пользователей.

### Преимущества реализации:

- **Эффективность:** Использование бинарного формата protobuf уменьшает размер передаваемых данных
- **Типобезопасность:** Строгая типизация через protobuf схему
- **Межъязыковая поддержка:** Возможность реализации клиентов на любом языке, поддерживающем gRPC
- **Масштабируемость:** Легко добавить новые методы в API
- **Разделение ответственности:** Отдельный gRPC сервис и веб-интерфейс

### Дальнейшее развитие:

- Добавление аутентификации и авторизации
- Поддержка streaming для больших списков терминов
- Кэширование для улучшения производительности
- Docker-контейнеризация для упрощения развертывания
- Интеграционные тесты


