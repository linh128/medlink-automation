import random
import string


def random_code(length=8):
    """Chuỗi ngẫu nhiên gồm chữ in hoa và số, vd 'K7Q2M9XA'."""
    return "".join(random.choices(string.ascii_uppercase + string.digits, k=length))


def random_phone():
    """Số điện thoại di động 10 số, đầu 09."""
    return "09" + "".join(random.choices(string.digits, k=8))
