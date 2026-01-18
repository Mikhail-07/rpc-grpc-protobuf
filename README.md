# Глоссарий терминов WebGL/WebGPU на gRPC

Система глоссария терминов, реализованная с использованием gRPC и Protocol Buffers.

## Быстрый старт

### 1. Установка зависимостей

```bash
# Для glossary_service
cd glossary_service
pip install -r requirements.txt
cd ..

# Для web_interface
cd web_interface
pip install -r requirements.txt
cd ..
```

### 2. Генерация protobuf кода

**Windows:**
```bash
generate_proto.bat
```

**Linux/Mac:**
```bash
chmod +x generate_proto.sh
./generate_proto.sh
```

### 3. Инициализация базы данных

```bash
cd glossary_service
python init_db.py
cd ..
```

### 4. Запуск сервисов

**Терминал 1 - gRPC сервер:**
```bash
cd glossary_service
python glossary.py
```

**Терминал 2 - Веб-интерфейс:**
```bash
cd web_interface
python app.py
```

### 5. Откройте браузер

Перейдите на `http://localhost:5000`

## Подробная документация

См. [REPORT.md](REPORT.md) для подробных инструкций и примеров использования.

## Структура проекта

- `protobufs/` - определение protobuf схемы
- `glossary_service/` - gRPC сервер
- `web_interface/` - веб-интерфейс на Flask


