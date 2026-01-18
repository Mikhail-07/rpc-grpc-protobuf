from concurrent import futures
import logging

import grpc
from sqlalchemy.orm import Session

from database import SessionLocal, engine, Base
from models import Term
from glossary_pb2 import (
    Term as ProtoTerm,
    GetTermRequest,
    GetTermResponse,
    ListTermsRequest,
    ListTermsResponse,
    SearchTermsRequest,
    SearchTermsResponse,
    AddTermRequest,
    AddTermResponse,
)
import glossary_pb2_grpc

# Создаем таблицы при запуске
Base.metadata.create_all(bind=engine)


def term_to_proto(term: Term) -> ProtoTerm:
    """Преобразование SQLAlchemy модели Term в protobuf сообщение Term"""
    return ProtoTerm(
        id=term.id,
        keyword=term.keyword,
        description=term.description
    )


class GlossaryService(glossary_pb2_grpc.GlossaryServiceServicer):
    def GetTerm(self, request: GetTermRequest, context):
        """Получить термин по ключевому слову"""
        db: Session = SessionLocal()
        try:
            term = db.query(Term).filter(Term.keyword == request.keyword).first()
            if not term:
                context.abort(grpc.StatusCode.NOT_FOUND, f"Term with keyword '{request.keyword}' not found")
            return GetTermResponse(term=term_to_proto(term))
        finally:
            db.close()

    def ListTerms(self, request: ListTermsRequest, context):
        """Получить список всех терминов"""
        db: Session = SessionLocal()
        try:
            terms = db.query(Term).all()
            proto_terms = [term_to_proto(term) for term in terms]
            return ListTermsResponse(terms=proto_terms)
        finally:
            db.close()

    def SearchTerms(self, request: SearchTermsRequest, context):
        """Поиск терминов по запросу (в keyword или description)"""
        db: Session = SessionLocal()
        try:
            search_query = f"%{request.query}%"
            terms = db.query(Term).filter(
                (Term.keyword.like(search_query)) |
                (Term.description.like(search_query))
            ).all()
            proto_terms = [term_to_proto(term) for term in terms]
            return SearchTermsResponse(terms=proto_terms)
        finally:
            db.close()

    def AddTerm(self, request: AddTermRequest, context):
        """Добавить новый термин"""
        db: Session = SessionLocal()
        try:
            # Проверяем, существует ли уже термин с таким keyword
            existing_term = db.query(Term).filter(Term.keyword == request.keyword).first()
            if existing_term:
                context.abort(grpc.StatusCode.ALREADY_EXISTS, f"Term with keyword '{request.keyword}' already exists")
            
            new_term = Term(keyword=request.keyword, description=request.description)
            db.add(new_term)
            db.commit()
            db.refresh(new_term)
            
            return AddTermResponse(term=term_to_proto(new_term), success=True)
        except Exception as e:
            db.rollback()
            context.abort(grpc.StatusCode.INTERNAL, f"Error adding term: {str(e)}")
        finally:
            db.close()


def serve():
    """Запуск gRPC сервера"""
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    glossary_pb2_grpc.add_GlossaryServiceServicer_to_server(
        GlossaryService(), server
    )
    server.add_insecure_port("[::]:50051")
    server.start()
    print("Glossary gRPC Server started, listening on port 50051")
    server.wait_for_termination()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    serve()


