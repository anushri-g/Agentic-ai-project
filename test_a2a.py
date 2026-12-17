
import json

from a2a_server.client import request_citation_verification


def main():

    content = """
    Sample Document states that the project
    began in 2020.

    Citation: sample.pdf, Page 5.
    """

    evidence = [
        {
            "source": "sample.pdf",
            "page": 2,
            "text": "The project began in 2020."
        }
    ]

    print("=" * 50)
    print("A2A COMMUNICATION TEST")
    print("=" * 50)

    result = request_citation_verification(
        content,
        evidence
    )

    print("\nSPECIALIST RESPONSE:")
    print(json.dumps(result, indent=2))

    print("\nA2A TEST COMPLETED")


if __name__ == "__main__":
    main()
