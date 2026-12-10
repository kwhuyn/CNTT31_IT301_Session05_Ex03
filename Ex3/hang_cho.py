"""Hàng chờ yêu cầu đặt xe GrabCar tại sân bay."""


class RideQueue:
    def __init__(self):
        self._items = []

    def join(self, code):
        match code:
            case "":
                return
            case _:
                self._items.append(code)

    def serve(self):
        match len(self._items):
            case 0:
                return None
            case _:
                return self._items.pop(0)

    def position(self, code):
        match code in self._items:
            case True:
                return self._items.index(code) + 1
            case False:
                return None

    def cancel(self, code):
        match code in self._items:
            case True:
                self._items.remove(code)
                return True
            case False:
                return False

    def size(self):
        return len(self._items)


if __name__ == "__main__":
    q = RideQueue()
    for code in ("YC01", "YC02", "YC03", "YC04"):
        q.join(code)
    print("Phục vụ:", q.serve(), q.serve())
    print("Vị trí của YC04:", q.position("YC04"))
    print("Vị trí của YC09:", q.position("YC09"))
    print("Hủy YC03:", q.cancel("YC03"), "| hủy YC09:", q.cancel("YC09"))
    print("Phục vụ:", q.serve(), "| tiếp:", q.serve(), "| còn lại:", q.size())