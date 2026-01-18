import os
from flask import Flask, render_template, request
import grpc

from glossary_pb2 import ListTermsRequest, SearchTermsRequest
from glossary_pb2_grpc import GlossaryServiceStub

app = Flask(__name__)

# Настройка подключения к gRPC серверу
glossary_host = os.getenv("GLOSSARY_HOST", "localhost")
glossary_channel = grpc.insecure_channel(f"{glossary_host}:50051")
glossary_client = GlossaryServiceStub(glossary_channel)


@app.route("/")
def index():
    """Отображение всех терминов"""
    try:
        request_pb = ListTermsRequest()
        response = glossary_client.ListTerms(request_pb)
        terms = response.terms
        return render_template("index.html", terms=terms, search_query="")
    except Exception as e:
        return render_template("index.html", terms=[], search_query="", error=str(e))


@app.route("/search")
def search():
    """Поиск терминов"""
    search_query = request.args.get("q", "")
    try:
        if search_query:
            request_pb = SearchTermsRequest(query=search_query)
            response = glossary_client.SearchTerms(request_pb)
            terms = response.terms
        else:
            # Если запрос пустой, показываем все термины
            request_pb = ListTermsRequest()
            response = glossary_client.ListTerms(request_pb)
            terms = response.terms
        
        return render_template("index.html", terms=terms, search_query=search_query)
    except Exception as e:
        return render_template("index.html", terms=[], search_query=search_query, error=str(e))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)


