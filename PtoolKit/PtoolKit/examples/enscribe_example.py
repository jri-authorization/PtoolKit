from PtoolKit import Enscribe


def main():
    """Example usage of Enscribe class using context manager"""

    filename = "$VOLUME.SUBVOLUME.FILENAME"
    print("Target file: {}".format(filename))

    # Example using context manager
    print("Using context manager:")
    try:
        with Enscribe(filename) as enscribe:
            print("Opened {} using context manager".format(filename))

            # Write some test data
            test_data = "Hello, Enscribe! This is a test message."
            enscribe.write(test_data)
            print("Wrote test data: {}".format(test_data))

            # Check last call status
            status = enscribe.get_last_call_status()
            if status == 0:
                print("SUCCESS: Operation completed successfully")
            else:
                print("ERROR: Last call status = {}".format(status))

    except RuntimeError as e:
        print("Error: {}".format(e))


if __name__ == "__main__":
    main()
