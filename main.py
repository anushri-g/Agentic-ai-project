
from rag.retriever import RAGRetriever


def main():

    print("=" * 50)
    print("       AI STUDY MATERIAL - RAG TEST")
    print("=" * 50)

    pdf_path = input(
        "\nEnter your PDF path: "
    ).strip().strip('"')

    rag = RAGRetriever()

    # Index PDF
    total_chunks = rag.index_pdf(pdf_path)

    print(f"\nTotal chunks indexed: {total_chunks}")

    # Ask questions
    while True:

        question = input(
            "\nAsk a question (or type exit): "
        ).strip()

        if question.lower() == "exit":
            break

        passages = rag.retrieve(question)

        print("\nRETRIEVED INFORMATION")
        print("-" * 40)

        for i, passage in enumerate(passages, start=1):

            print(f"\nPassage {i}")
            print(passage["text"])

            print(
                f"\nSource: {passage['source']}"
                f" | Page: {passage['page']}"
            )

            print("-" * 40)


if __name__ == "__main__":
    main()
