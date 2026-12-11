from isolation import analyze


if __name__ == "__main__":
    result = analyze({"A": "center", "B": "village"}, [("A", "B", 1)])
    assert result["isolated"] == []

    result = analyze({"A": "center", "B": "village", "C": "village"},
                     [("B", "C", 2)])
    assert result["components"] == [["B", "C"]]

    result = analyze({"B": "city"}, [])
    assert result["isolated"] == ["B"]

    result = analyze({"A": "center", "B": "village", "C": "center"},
                     [("A", "B", 1), ("B", "C", 1)])
    assert result["distances"]["B"] == 1

    result = analyze({"A": "center", "B": "village"}, [])
    assert result["isolated"] == ["B"]

    print("Усі тести пройдено")
