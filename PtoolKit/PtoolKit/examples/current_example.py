from PtoolKit import Current


def main():
    # Create Current class instance
    current = Current()

    try:
        # Begin transaction
        current.begin()

        # Perform database operations here
        # ...

        # Commit transaction
        current.commit()

    except RuntimeError as e:
        # Rollback on error
        print("Error: {}".format(e))
        current.rollback()


if __name__ == "__main__":
    main()
