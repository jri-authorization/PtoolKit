from PtoolKit import Process
from PtoolKit.encoding_config import get_encoding


def main():
    # Create Process class instance
    process = Process("$0")

    try:
        # Open process
        process.open()
        print("Opened process: $0")

        # Send message using write
        # You can use string directly - it will be encoded using configured encoding (default: shift_jis)
        encoding = get_encoding()
        message = "Hello, Process! This is a test message."
        process.write(message)
        print("Message sent: {}".format(message))

        print("SUCCESS: Message sent successfully")

    except RuntimeError as e:
        print("Runtime Error: {}".format(e))
    except TypeError as e:
        print("Type Error: {}".format(e))
    except Exception as e:
        print("Unexpected Error: {}".format(e))
    finally:
        # Close process
        process.close()
        print("Process closed")


if __name__ == "__main__":
    main()
