from PtoolKit import TACL


def main():
    tacl = TACL()
    
    try:
        result = tacl.command("WHO")
        print("Command output:")
        print(result)
    except RuntimeError as e:
        print("Error: {}".format(e))


if __name__ == "__main__":
    main()
