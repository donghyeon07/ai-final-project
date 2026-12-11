# -*- coding: utf-8 -*-
"""main.py 에서 고친 것이 다시 망가지지 않는지 지키는 테스트."""
import pytest

import config
from main import 읽기, 정제

설정 = config.DOMAINS["수면기록"]


def 행(시간, 구분="밤잠"):
    """테스트용 행 하나를 만든다."""
    return {"날짜": "2026-03-04", "구분": 구분, "시간": 시간}


def test_정상_행은_남는다():
    남김, 버림 = 정제([행("7")], 설정)
    assert 남김 == [("2026-03-04", "밤잠", 7)]


def test_빈_칸은_버린다():
    남김, 버림 = 정제([행("")], 설정)
    assert 남김 == []
    assert 버림["수치가 비어 있음"] == 1


@pytest.mark.parametrize("값, 남는가", [
    ("-1", False), ("0", True), ("23", True), ("24", True), ("25", False),
])
def test_경계값_24시간은_유효하다(값, 남는가):
    남김, 버림 = 정제([행(값)], 설정)
    assert (len(남김) == 1) == 남는가


@pytest.mark.parametrize("구간, 시간", [
    ("13:30~20:30", 7),
    ("23:30~05:30", 6),
    ("23:30~00:30", 1),
])
def test_시각_구간은_자정을_넘어도_시간으로_바뀐다(구간, 시간):
    남김, 버림 = 정제([행(구간)], 설정)
    assert 남김 == [("2026-03-04", "밤잠", 시간)]


@pytest.mark.parametrize("구간", ["23:00~05:30", "25:00~03:00", "7시간"])
def test_정시가_아니거나_이상한_값은_숫자가_아님으로_버린다(구간):
    남김, 버림 = 정제([행(구간)], 설정)
    assert 남김 == []
    assert 버림["숫자가 아님"] == 1


def test_없는_파일은_조용히_넘어가지_않는다():
    with pytest.raises(FileNotFoundError):
        읽기("data/없는파일.csv")