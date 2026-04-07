from agent import graph

TEST_CASES = [
    "Xin chào! Tôi đang muốn đi du lịch nhưng chưa biết đi đâu.",
    "Tìm giúp tôi chuyến bay từ Hà Nội đi Đà Nẵng",
    "Tôi ở Hà Nội, muốn đi Phú Quốc 2 đêm, budget 5 triệu. Tư vấn giúp!",
    "Tôi muốn đặt khách sạn",
    "Giải giúp tôi bài tập lập trình Python về linked list",
]


def main() -> None:
    for index, prompt in enumerate(TEST_CASES, start=1):
        print("=" * 80)
        print(f"TEST {index}")
        print(f"User: {prompt}")
        print("-" * 80)
        try:
            result = graph.invoke({"messages": [("human", prompt)]})
            final = result["messages"][-1]
            print(final.content)
        except Exception as exc:
            print(f"Lỗi khi chạy test {index}: {exc}")
        print()


if __name__ == "__main__":
    main()
