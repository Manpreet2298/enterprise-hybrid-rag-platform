import argparse
from app.services.ingestion import IngestionService

def main():
    parser = argparse.ArgumentParser(description="Create or update department RAG in Qdrant")
    parser.add_argument("--folder", required=True)
    parser.add_argument("--rag_name", required=True)
    parser.add_argument("--department", default="")
    args = parser.parse_args()
    result = IngestionService().ingest_folder(args.folder, args.rag_name, args.department)
    print(result)

if __name__ == "__main__":
    main()
