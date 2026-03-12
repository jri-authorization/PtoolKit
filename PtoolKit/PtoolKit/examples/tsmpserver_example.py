from PtoolKit import TsmpServer
from PtoolKit.encoding_config import get_encoding


def main():
    try:
        # Connect to server
        server = TsmpServer("$PM", "SERVER1")
        server.setTimeout(500)  # 5 second timeout

        # Send message and receive response
        # Response is returned as bytes (SJIS encoded for NonStop server)
        encoding = get_encoding()
        send_message = b"Hello, Server!"
        response = server.service(send_message)

        # Decode response using configured encoding (default: shift_jis)
        print("Response: {}".format(response.decode(encoding, errors="replace")))

    except RuntimeError as e:
        print("Error: {}".format(e))
    except Exception as e:
        print("Unexpected error: {}".format(e))


if __name__ == "__main__":
    main()
