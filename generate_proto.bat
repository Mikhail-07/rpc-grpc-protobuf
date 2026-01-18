@echo off
REM Скрипт для генерации protobuf кода (Windows)

echo Генерация protobuf кода для glossary_service...
cd glossary_service
python -m grpc_tools.protoc -I../protobufs --python_out=. --grpc_python_out=. ../protobufs/glossary.proto
cd ..

echo Генерация protobuf кода для web_interface...
cd web_interface
python -m grpc_tools.protoc -I../protobufs --python_out=. --grpc_python_out=. ../protobufs/glossary.proto
cd ..

echo Генерация завершена!


