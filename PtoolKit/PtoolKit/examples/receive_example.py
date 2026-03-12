from datetime import datetime

from PtoolKit import RECEIVE
from PtoolKit.encoding_config import get_encoding


def main():
    receiver = RECEIVE()
    receiver.open()
    try:
        while True:
            data = receiver.read()
            if data is None:
                print("[INFO] No more data. Exiting.")
                break

            encoding = get_encoding()
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            # Decode received data using configured encoding (default: shift_jis)
            data_str = data.decode(encoding, errors="replace")
            msg = "[{}] {}".format(now, data_str)
            print(msg)
            # Reply can accept string - it will be encoded automatically
            receiver.reply(msg)
    finally:
        receiver.close()


if __name__ == "__main__":
    main()