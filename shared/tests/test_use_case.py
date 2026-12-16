import pytest

from ..use_case import UseCase


class DivideByTwo(UseCase[int]):
    def __init__(self, value: int) -> None:
        super().__init__(value)
        self.value = value

    def _perform(self) -> None:
        self.result = self.value // 2

    def validate(self) -> None:
        if not isinstance(self.value, int):
            return self.add_error("not an integer")
        if not ((self.value % 2) == 0):
            return self.add_error("not even")
        if self.value == 8888:
            return self.add_error(33)  # type: ignore[arg-type]


def test_perform_or_raise_when_ok() -> None:
    instance = DivideByTwo.perform_or_raise(22)

    assert instance.is_valid() is True
    assert instance.errors == []
    assert instance.is_valid()
    assert instance.result == 11


def test_perform_or_raise_when_error() -> None:
    with pytest.raises(UseCase.Error, match="not even"):
        DivideByTwo.perform_or_raise(21)
    with pytest.raises(UseCase.Error, match="not an integer"):
        DivideByTwo.perform_or_raise("33")


def test_perform_or_raise_when_invalid_error_returned() -> None:
    with pytest.raises(TypeError, match="error must be str or Exception, got int"):
        DivideByTwo.perform_or_raise(8888)


class FailsInPerform(UseCase[None]):
    def _perform(self) -> None:
        self.add_error("failed")


def test_perform_or_raise_raises_an_error_added_while_performing() -> None:
    with pytest.raises(UseCase.Error, match="failed"):
        FailsInPerform.perform_or_raise()


def test_perform_returns_the_errors_instead_of_raising() -> None:
    assert DivideByTwo.perform(22).result == 11
    assert [str(e) for e in DivideByTwo.perform(21).errors] == ["not even"]
    assert [str(e) for e in FailsInPerform.perform().errors] == ["failed"]
