# main.py
import argparse, sys
from query import answer_question, format_output

def main():
    parser = argparse.ArgumentParser(description="PT-LT100 Manual Q&A")
    parser.add_argument("--ingest", action="store_true", help="Download and extract PDF")
    parser.add_argument("--extract", action="store_true", help="Run vision extraction on pages")
    parser.add_argument("--build-index", action="store_true", help="Build FAISS search index")
    parser.add_argument("--ask", type=str, help="Ask a how-to question")
    parser.add_argument("--eval", action="store_true", help="Run evaluation suite")
    args = parser.parse_args()

    if args.ingest:
        from ingest import download_pdf, extract_pages
        download_pdf()
        extract_pages()

    elif args.extract:
        from extract import run_extraction
        run_extraction()

    elif args.build_index:
        from index import build_index
        build_index()

    elif args.ask:
        result = answer_question(args.ask)
        format_output(result)

    elif args.eval:
        from evaluate import run_eval
        run_eval()

    else:
        parser.print_help()

if __name__ == "__main__":
    main()
