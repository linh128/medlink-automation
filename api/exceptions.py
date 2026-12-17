class KnownBug(Exception):
    """Bug server đã biết. Test ném KnownBug khi gặp đúng hiện tượng của bug, kết hợp với
    @pytest.mark.xfail(strict=True, raises=KnownBug): bug khác vẫn báo đỏ, còn khi server
    đã sửa thì test XPASS và strict=True buộc ta gỡ marker."""


def raise_if_known_bug(condition, description):
    if condition:
        raise KnownBug(description)
