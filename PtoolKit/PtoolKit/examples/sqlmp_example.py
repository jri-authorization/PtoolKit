from PtoolKit import SQLMP


def main():
    sqlmp = SQLMP()
    
    # Execute SELECT queries
    queries = [
        "SELECT * FROM =TESTDBA;",
        "SELECT * FROM =TESTDBB;"
    ]
    
    for query in queries:
        try:
            result = sqlmp.execute("$VOLUME.SUBVOLUME", query)
            print("Query: {}".format(query))
            print("Result: {}".format(result))
            print("-" * 50)
        except Exception as e:
            print("Error executing '{}': {}".format(query, e))


if __name__ == "__main__":
    main()
